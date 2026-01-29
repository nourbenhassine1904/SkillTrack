def notifications_count(request):
    if request.user.is_authenticated:
        return {
            "notif_unread_count": request.user.notifications.filter(is_read=False).count()
        }
    return {"notif_unread_count": 0}
