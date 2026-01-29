# comments/routing.py
from django.urls import path
from .consumers import EvidenceCommentsConsumer

websocket_urlpatterns = [
    path("evidence/<int:evidence_id>/", EvidenceCommentsConsumer.as_asgi()),
]
