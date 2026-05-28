from .models import Listing

def count_listing_in_watchlist(request):
    if request.user.is_authenticated:
        watchlisted_listing = len(Listing.objects.filter(watchlist=request.user))
        return {'watchlisted_listing':watchlisted_listing}
    else:
        return {'watchlisted_listing':0}