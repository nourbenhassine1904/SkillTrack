from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static


urlpatterns = [
    path("admin/", admin.site.urls),

    # Auth Django (login/logout/password change)
    path("accounts/", include("django.contrib.auth.urls")),

    # Vos apps
    path("", include("dashboard.urls")),        # page d'accueil
    path("users/", include("accounts.urls")),   # profil, etc.
    path("skills/", include("skills.urls")),
    path("portfolio/", include("portfolio.urls")),
    path("reviews/", include("reviews.urls")),
    path("notifications/", include("notifications.urls")),

]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
