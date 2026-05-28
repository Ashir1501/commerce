from django.contrib.auth import authenticate, login, logout
from django.db import IntegrityError
from django.http import JsonResponse
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from .forms import CreateListingForm, BidForm, CommentForm
from .models import User, Listing, Category, Comment, Bid
from django.contrib.auth.decorators import login_required
from django.core.serializers import serialize
from django.core.paginator import Paginator
from django.views.decorators.cache import cache_control
import json

# This makes sure the index page is not cached
@cache_control(no_cache=True, must_revalidate=True, no_store=True)
def index(request):
    listings = Listing.objects.filter(active=True)
    paginator = Paginator(listings,2)
    page_number = request.GET.get("page")
    page_obj = paginator.get_page(page_number)
    context={
        'listings':listings,
        'page_obj':page_obj
    }
    return render(request, "auctions/index.html",context)

# not to cache login page so none of the credentials would be cached
@cache_control(no_cache=True, must_revalidate=True, no_store=True)
def login_view(request):
    # if browser back arrow pressed after login then login page wont be accessed again
    if request.user.is_authenticated:
        return redirect('index')
    if request.method == "POST":
        
        # Attempt to sign user in
        username = request.POST.get("username", None)
        password = request.POST.get("password", None)
        if username and password:
            user = authenticate(request, username=username, password=password)
        else:
            messages.error(request,'Opps Something Went Wrong....')
            return redirect('login')
        # Check if authentication successful
        if user is not None:
            login(request, user)
            context = {
                'message': user.username,
                'signedIn': True
            }
            messages.success(request, f"signed in as <b>{user.username}</b>")
            if request.POST.get('next'):
                next_page = request.POST.get('next', '/') # Get 'next' page
                return redirect(next_page)
            return redirect('index')
        else:
            messages.error(request, "Invalid username and/or password.")
            return render(request, "auctions/login.html")
    else:
        return render(request, "auctions/login.html")

@login_required()
def logout_view(request):
    logout(request)
    return redirect("index")

# make sure not to cache register page and none of the credentials will be cached
@cache_control(no_cache=True, must_revalidate=True, no_store=True)
def register(request):
    if request.user.is_authenticated:
        return redirect('index')
    if request.method == "POST":
        username = request.POST["username"]
        email = request.POST["email"]

        # Ensure password matches confirmation
        password = request.POST["password"]
        confirmation = request.POST["confirmation"]
        if password != confirmation:
            messages.error(request, "Invalid username and/or password.")
            return render(request, "auctions/register.html")

        # Attempt to create new user
        try:
            user = User.objects.create_user(username, email, password)
            user.save()
        except IntegrityError:
            messages.error(request, "Username already taken.")
            return render(request, "auctions/register.html")
        login(request, user)
        return redirect("index")
    else:
        return render(request, "auctions/register.html")

#make sure not to cache "listing creation" page and if the user is authenticated
@cache_control(no_cache=True, must_revalidate=True, no_store=True)
@login_required()    
def listings(request):
    if request.method == 'POST':
        form  = CreateListingForm(request.POST)
        form.instance.created_by = request.user
        if form.is_valid():
            category = form.cleaned_data['category']
            custom_category = form.cleaned_data['custom_category']
            # if user provide custom category and no category then the form will hold custom category data
            if custom_category and not category:
                category_instance = Category.objects.create(name=custom_category)
                form.instance.category = category_instance
            form.save()
            messages.success(request,'Listing Created Successfully')
            return redirect('index')
        else:
            #if form is not valid then this will generate errors with prefilled data
            return render(request, 'auctions/listing.html',{'form':form})
    form = CreateListingForm()
    return render(request, 'auctions/listing.html',{'form':form})

#Detail Page of listings
def listing_detail(request, id):
    listing = get_object_or_404(Listing,pk=id)
    comments = Comment.objects.filter(listing=listing)
    in_watchlist = None
    bidForm = BidForm()
    commentForm = CommentForm()
    total_bids = len(Bid.objects.filter(listing=listing))
    if Bid.objects.filter(listing=listing).exists():
        recent_bid_by = Bid.objects.filter(listing=listing).first().created_by.username
    else:
        recent_bid_by = None
    if request.user.is_authenticated:
        user = get_object_or_404(User,pk = request.user.pk)
        in_watchlist = user.watchlisted_listings.filter(pk=id).exists()
    return render(request,'auctions/detail.html',{
        'listing':listing, 
        'comments':comments, 
        'in_watchlist':in_watchlist, 
        'bidForm':bidForm,
        'total_bids':total_bids,
        'recent_bid_by':recent_bid_by,
        'commentForm':commentForm
        })

@login_required()
def watchlist(request):
   
    method = request.POST.get("_method", request.method)
 
    # this adds a user to listings watchlist
    if method == "POST":
        try:
            listing = get_object_or_404(Listing,pk = request.POST['listing_id'])
            listing.watchlist.add(request.user)
            
            total_user_listing = len(Listing.objects.filter(watchlist = request.user))
            return JsonResponse({'total_user_listing':total_user_listing})
        except Exception:
            return JsonResponse({'error':'Oops...'},status=500)
    
    # this removes the user from listings watchlist
    if method == "PUT":
        try:
            listing = get_object_or_404(Listing,pk = request.POST.get('listing_id'))
            listing.watchlist.remove(request.user)
            
            total_user_listing = len(Listing.objects.filter(watchlist = request.user))
            return JsonResponse({'total_user_listing':total_user_listing})
        except Exception as e:
            return JsonResponse({'error':'Oops...'},status=500)
    
    # this gets all the listings in watchlist for the specific user
    listings = Listing.objects.filter(watchlist = request.user)
    paginator = Paginator(listings,2)
    page_number = request.GET.get("page")
    page_obj = paginator.get_page(page_number)
    context = {
        'listings':listings,
        'watchlist': True,
        'page_obj': page_obj
    }
    return render(request, 'auctions/index.html', context)

# gets all the active listing by default 
def category_view(request,cat_name=None):
    categories = Category.objects.all()
    if cat_name and cat_name!="all":
        category = get_object_or_404(Category, name = cat_name)
        listings = Listing.objects.filter(active=True, category=category)
    else:
        listings = Listing.objects.filter(active=True)
    paginator = Paginator(listings,2)
    page_number = request.GET.get("page")
    page_obj = paginator.get_page(page_number)
    return render(request,'auctions/categories.html',{'categories':categories,'listings':listings, 'page_obj':page_obj})

# filters listings based of categories
def filter_listings(request,name):
    try:
        if name == 'all':
            listings = Listing.objects.filter(active=True)
        else:
            category = get_object_or_404(Category,name=name)
            listings = Listing.objects.filter(category=category, active=True)

        paginator = Paginator(listings,2)
        page_number = request.GET.get("page",1)
        page_obj = paginator.get_page(page_number)

        # a json formated string will be returned
        # this will only include the fields in listing model leaving get_current_price() instance method which is needed
        data = serialize('json',page_obj,fields=('id','title','description','created_at','img_url')) 

        # converting to python list of dictionaries
        list_of_listings = json.loads(data)

        #including the instance method get_current_price()
        for listing_dict in list_of_listings:
            listing_id = listing_dict['pk']
            listing_obj = get_object_or_404(Listing,pk=listing_id)
            if listing_obj:
                listing_dict['current_price']=listing_obj.get_current_price()

        context = {
            'listings':list_of_listings,
            'pagination':{
                'has_next':page_obj.has_next(),
                'has_previous': page_obj.has_previous(),
                'num_pages': paginator.num_pages,
                'current_page': page_obj.number,

            }
        }
        return JsonResponse(context)
    except Exception as e:
        return JsonResponse({'error':str(e)})


def watchlist_count(request):
    if request.user.is_authenticated:
        count = Listing.objects.filter(watchlist=request.user).count()
        return JsonResponse({'count': count})
    else:
        return JsonResponse({'count': 0})