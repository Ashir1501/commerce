from django.urls import re_path
from .consumers import BidConsumer

websocket_urlpatterns = [
     re_path(r'ws/bid/(?P<listing_id>\w+)/$', BidConsumer.as_asgi()), #as_asgi -> consumer to asgi compatible app
]