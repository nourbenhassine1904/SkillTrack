from django.conf import settings
from django.db import models
from django.utils import timezone

class Notification(models.Model):
    TYPE_CHOICES = [
        ("REVIEW_DONE", "Review done"),
        ("SYSTEM", "System"),
    ]

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="notifications")
    notif_type = models.CharField(max_length=30, choices=TYPE_CHOICES, default="SYSTEM")
    title = models.CharField(max_length=120)
    message = models.TextField(blank=True)
    url = models.CharField(max_length=255, blank=True)  # lien cliquable vers une page (ex: détail preuve)
    is_read = models.BooleanField(default=False)

    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.user} - {self.title}"
