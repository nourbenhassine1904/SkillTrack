# notifications/routing.py
from django.urls import path
from .consumers import NotificationsConsumer

websocket_urlpatterns = [
    path("", NotificationsConsumer.as_asgi()),
]
