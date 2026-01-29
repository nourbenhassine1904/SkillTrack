from django.urls import path
from .views import ReviewQueueView, ReviewEvidenceView

app_name = "reviews"

urlpatterns = [
    path("queue/", ReviewQueueView.as_view(), name="queue"),
    path("<int:pk>/", ReviewEvidenceView.as_view(), name="review"),
]
