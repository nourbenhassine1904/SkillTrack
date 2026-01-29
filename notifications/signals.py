# notifications/signals.py
from asgiref.sync import async_to_sync
from channels.layers import get_channel_layer
from django.db.models.signals import post_save
from django.dispatch import receiver

from .models import Notification


@receiver(post_save, sender=Notification)
def realtime_push_notification(sender, instance: Notification, created, **kwargs):
    if not created:
        return

    channel_layer = get_channel_layer()
    group_name = f"user_{instance.user_id}_notifications"

    payload = {
        "type": "notification",
        "id": instance.id,
        "title": getattr(instance, "title", "") or "Notification",
        "message": getattr(instance, "message", "") or "",
        "created_at": instance.created_at.strftime("%d/%m/%Y %H:%M") if getattr(instance, "created_at", None) else "",
        "unread_count": Notification.objects.filter(user_id=instance.user_id, is_read=False).count(),
    }

    async_to_sync(channel_layer.group_send)(
        group_name,
        {"type": "push_notification", "payload": payload}
    )
