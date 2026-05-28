import json
from channels.generic.websocket import AsyncWebsocketConsumer
from django.contrib.auth.models import AnonymousUser
from django.core.exceptions import ValidationError
from .models import Bid, Listing, Comment
from asgiref.sync import sync_to_async
from django.db import transaction

class BidConsumer(AsyncWebsocketConsumer):
    async def connect(self):

        self.listing_id = self.scope['url_route']['kwargs']['listing_id']
        self.listing_group_name = f'listing_{self.listing_id}'
        
        # Join room group
        await self.channel_layer.group_add(
            self.listing_group_name,
            self.channel_name
        )

        await self.accept()

    async def disconnect(self, close_code):
        # Leave room group
        await self.channel_layer.group_discard(
            self.listing_group_name,
            self.channel_name
        )

    @staticmethod
    @sync_to_async
    def get_listing(listing_id):
        from .models import Listing
        return Listing.objects.get(id=listing_id)  

    async def receive(self, text_data):
        data = json.loads(text_data)

        user = self.scope['user']

        #checks if user is anonymous
        if isinstance(user, AnonymousUser) or not user.is_authenticated:
            await self.send(text_data=json.dumps({
                'error': 'You must be logged in to place a bid or comment.'
            }))
            return

        try:
            listing_id = self.listing_id
            listing = await BidConsumer.get_listing(listing_id)

            # if block executes to close the bid
            if data.get('close'):
                try:

                    @sync_to_async
                    def deactivate_listing(listing_id):
                        from .models import Listing , Bid
                        # a safe block -> if an error occurs within this block then rollbacks to the starting point
                        # rollbacks any entries made in databases
                        with transaction.atomic():
                            #select_for_update() -> locks this row/entry for current user and releases to other users once done
                            listing = Listing.objects.select_for_update().get(id = listing_id)
                            if not listing.active:
                                raise ValidationError("Listing already closed")
                            bid = Bid.objects.filter(listing=listing).first()
                            if bid:
                                listing.active = False
                                listing.won_by = bid.created_by
                                listing.save()
                                return listing.title, listing.won_by.username, listing.created_by.username
                            else:
                                raise ValidationError("NO Bids Placed")

                    listing_title, listing_won_by, listing_created_by = await deactivate_listing(listing_id)
                    
                    await self.channel_layer.group_send(
                        self.listing_group_name,
                        {
                            'type':'close_bid',
                            'listing_active': False,
                            'message':f"Listing '{listing_title}' won by {listing_won_by}",
                            'listing_won_by': listing_won_by,
                            'listing_created_by':listing_created_by
                        }
                    )
                except ValidationError as e:
                    await self.send(text_data=json.dumps({
                        'error': e.message
                    }))     
                except Exception as e:
                    await self.send(text_data=json.dumps({
                        'error': str(e)
                    }))
            #this elif block executes to create a comment
            elif(data.get('comment')):
                try:
                    comment_content = data.get('comment')
                    comment_inst = Comment(
                        text = comment_content,
                        created_by = user,
                        listing = listing
                    )
                    await sync_to_async(comment_inst.save)()

                    await self.channel_layer.group_send(
                        self.listing_group_name,
                        {
                            'type':'create_comment',
                            'comment': comment_inst.text,
                            'comment_by':comment_inst.created_by.username
                        }
                    )
                except Exception as e:
                    await self.send(text_data=json.dumps({
                        'error':str(e)
                    }))
            #this else block executes to place a bid
            else:
                try:
                    bid_price = data.get('amount')

                    @sync_to_async
                    def place_bid(user,listing_id,bid_price):
                        from .models import Listing, Bid
                        
                        with transaction.atomic():
                            # Lock the listing so only one bid can be processed at a time
                            listing = Listing.objects.select_for_update().get(id=listing_id)
                            current_price = listing.get_current_price()

                            if not listing.active:
                                raise ValidationError("Cannot place Bid on a Closed Listing")
                            
                            # The below logic is also defined in the model itself
                            # but validating even before creating bid model increase performance
                            if Bid.objects.filter(listing = listing).exists():
                                if float(bid_price) <= current_price:
                                    raise ValidationError("Bid Price Must Be Greater Than Current Price")
                            else:
                                if float(bid_price) < current_price:
                                    raise ValidationError("Bid must not be less than the starting price")

                            bid = Bid(
                                bid_price=bid_price,
                                listing=listing,
                                created_by=user
                            )
                                
                            bid.full_clean()   # Triggers validation logic
                            bid.save()          # this triggers clean() method
                            return bid

                    bid = await place_bid(user,listing_id,bid_price)

                    @sync_to_async
                    def get_total_bids(listing_id):
                        listing = Listing.objects.get(id=listing_id)
                        total_bids = Bid.objects.filter(listing=listing).count()
                        return total_bids
                    
                    total_bids = await get_total_bids(listing_id)

                    # Broadcast to everyone 
                    await self.channel_layer.group_send(
                        self.listing_group_name,
                        {
                            'type': 'bid_update',
                            'bid_price': str(bid_price),
                            'message': f"{user} has made a bid on {listing.title}",
                            'recent_bid_by':user.username,
                            'total_bids':total_bids
                        }
                        )
                except ValidationError as e:
                    # Send error only to sender
                    if hasattr(e, 'message_dict'):
                        error_message = e.message_dict.get('bid_price',['Invalid bid'])[0]
                    else:
                        error_message = e.message
                    await self.send(text_data=json.dumps({
                        'error': error_message
                    }))
                except Listing.DoesNotExist:
                    await self.send(text_data=json.dumps({
                        'error': 'Listing does not exist.'
                    }))
        except Exception as e:
            await self.send(text_data=json.dumps({
                'error': str(e)
            }))


    async def bid_update(self, event):
        # Broadcast bid update to all users
        await self.send(text_data=json.dumps({
            'bid_price': event['bid_price'],
            'message':event['message'],
            'recent_bid_by': event['recent_bid_by'],
            'total_bids':event['total_bids']
        }))

    async def close_bid(self, event):
        await self.send(text_data=json.dumps({
            'listing_active': event['listing_active'],
            'message':event['message'],
            'listing_won_by':event['listing_won_by'],
            'listing_created_by':event['listing_created_by']
        }))

    async def create_comment(self,event):
        await self.send(text_data=json.dumps({
            'comment':event['comment'],
            'comment_by':event['comment_by']
        }))
