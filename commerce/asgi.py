"""
ASGI config for commerce project.

It exposes the ASGI callable as a module-level variable named ``application``.

For more information on this file, see
https://docs.djangoproject.com/en/3.0/howto/deployment/asgi/
"""

import os
import django
#defines which settings file to use
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'commerce.settings')
#sets up the django application
django.setup()

from django.core.asgi import get_asgi_application 
from channels.routing import ProtocolTypeRouter, URLRouter
from channels.auth import AuthMiddlewareStack
from auctions.routing import websocket_urlpatterns


application = ProtocolTypeRouter({  # handles different types of connection
    "http": get_asgi_application(), # http request handling
    "websocket": AuthMiddlewareStack( # wraps websocket connection with django's session-based authentication so can access user in consumer
        URLRouter(                      #connects websocket urls to appropriate consumers
            websocket_urlpatterns
        )
    ),
})