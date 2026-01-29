from .models import Notification

def notify(user, title, message="", url="", notif_type="SYSTEM"):
    Notification.objects.create(
        user=user,
        title=title,
        message=message,
        url=url,
        notif_type=notif_type,
    )
