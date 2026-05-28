from django.contrib.auth.models import AbstractUser
from django.db import models
from django.core.exceptions import ValidationError

class User(AbstractUser):
    pass

class Category(models.Model):
    name = models.CharField(max_length=100, unique=True)

    def __str__(self):
        return self.name

class Listing(models.Model):
    title = models.CharField(max_length=100)
    description = models.TextField()
    starting_bid = models.DecimalField(max_digits=10,decimal_places=2)
    img_url = models.URLField(blank=True, null=True)
    active = models.BooleanField(default=True)
    category = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True, blank=True)
    watchlist = models.ManyToManyField(User, blank=True, related_name='watchlisted_listings')
    created_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='listings')
    created_at = models.DateTimeField(auto_now_add=True)
    won_by = models.ForeignKey(User, on_delete=models.SET_NULL, related_name='successfull_bids',null=True,blank=True)

    def __str__(self):
        return f"id: {self.id} - {self.title}"
    
    def get_current_price(self):
        highest_bid = self.bids.order_by('-bid_price').first()
        return highest_bid.bid_price if highest_bid else self.starting_bid
    
class Bid(models.Model):
    bid_price = models.DecimalField(max_digits=10,decimal_places=2)
    listing = models.ForeignKey(Listing, on_delete=models.CASCADE, related_name='bids')
    created_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='bids')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.bid_price} on {self.listing.title[:30]} by {self.created_by}"
    
    class Meta:
        ordering = ['-created_at'] #shows latest bids first

    # overriding clean method -> before saving data this below code validates it
    def clean(self):
        super().clean() #this ensures default validation logic of parent class also gets executed
        if not Bid.objects.filter(listing=self.listing).exists():
            if self.bid_price < self.listing.starting_bid:
                raise ValidationError({'bid_price':'Bid must be greater than or equal to starting bid'})
        elif self.bid_price <= self.listing.get_current_price():
            raise ValidationError({'bid_price':'Bid Price must be greater than the current highest Price'})
    
    #overriding save method which calls full_clean() method
    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args,**kwargs)

class Comment(models.Model):
    text = models.TextField()
    listing = models.ForeignKey(Listing,on_delete=models.CASCADE,related_name='comments')
    created_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='comments')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.created_by} on {self.listing}: {self.text[:30]}..."
    
    class Meta:
        ordering = ['created_at'] #shows oldest comments first
