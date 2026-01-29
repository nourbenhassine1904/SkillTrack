import json
from channels.generic.websocket import AsyncWebsocketConsumer
from channels.db import database_sync_to_async
from django.utils import timezone

from portfolio.models import Evidence
from .models import Comment


class EvidenceCommentsConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        self.evidence_id = self.scope["url_route"]["kwargs"]["evidence_id"]
        self.group_name = f"evidence_{self.evidence_id}"

        # Autoriser seulement users connectés
        if self.scope["user"].is_anonymous:
            await self.close()
            return

        await self.channel_layer.group_add(self.group_name, self.channel_name)
        await self.accept()

    async def disconnect(self, close_code):
        await self.channel_layer.group_discard(self.group_name, self.channel_name)

    async def receive(self, text_data):
        data = json.loads(text_data)
        body = (data.get("body") or "").strip()
        is_internal = bool(data.get("is_internal", False))

        if not body:
            return

        comment = await self._create_comment(body, is_internal)

        payload = {
            "author": comment.author.username,
            "body": comment.body,
            "is_internal": comment.is_internal,
            "created_at": timezone.localtime(comment.created_at).strftime("%d/%m/%Y %H:%M"),
        }

        await self.channel_layer.group_send(
            self.group_name,
            {"type": "broadcast_comment", "payload": payload}
        )

    async def broadcast_comment(self, event):
        await self.send(text_data=json.dumps(event["payload"]))

    @database_sync_to_async
    def _create_comment(self, body, is_internal):
        evidence = Evidence.objects.get(pk=self.evidence_id)
        return Comment.objects.create(
            evidence=evidence,
            author=self.scope["user"],
            body=body,
            is_internal=is_internal,
        )
