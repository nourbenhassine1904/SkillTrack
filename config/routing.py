# config/routing.py
from django.urls import path
from channels.routing import URLRouter

import comments.routing
import notifications.routing

websocket_urlpatterns = [
    path("ws/comments/", URLRouter(comments.routing.websocket_urlpatterns)),
    path("ws/notifications/", URLRouter(notifications.routing.websocket_urlpatterns)),
]
