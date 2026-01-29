# notifications/consumers.py
import json
from channels.generic.websocket import AsyncWebsocketConsumer
from channels.db import database_sync_to_async

from .models import Notification  # adaptez si votre modèle s'appelle autrement


class NotificationsConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        user = self.scope["user"]
        if user.is_anonymous:
            await self.close()
            return

        self.user = user
        self.group_name = f"user_{user.id}_notifications"

        await self.channel_layer.group_add(self.group_name, self.channel_name)
        await self.accept()

        # Envoyer un "state" initial (ex: unread_count)
        unread = await self._unread_count()
        await self.send(text_data=json.dumps({
            "type": "state",
            "unread_count": unread,
        }))

    async def disconnect(self, close_code):
        if hasattr(self, "group_name"):
            await self.channel_layer.group_discard(self.group_name, self.channel_name)

    async def receive(self, text_data):
        """
        Optionnel : on peut recevoir des actions depuis le front
        ex: {"action": "mark_all_read"}
        """
        data = json.loads(text_data or "{}")
        action = data.get("action")

        if action == "mark_all_read":
            await self._mark_all_read()
            unread = await self._unread_count()
            await self.send(text_data=json.dumps({
                "type": "state",
                "unread_count": unread,
            }))

    async def push_notification(self, event):
        """
        Reçoit les events envoyés par group_send
        """
        await self.send(text_data=json.dumps(event["payload"]))

    @database_sync_to_async
    def _unread_count(self):
        return Notification.objects.filter(user=self.user, is_read=False).count()

    @database_sync_to_async
    def _mark_all_read(self):
        Notification.objects.filter(user=self.user, is_read=False).update(is_read=True)
