from django.urls import path
from . import views

app_name = "portfolio"

urlpatterns = [
    # Student
    path("mine/", views.MyEvidenceListView.as_view(), name="my_list"),
    path("create/", views.EvidenceCreateView.as_view(), name="create"),
    path("<int:pk>/", views.EvidenceDetailView.as_view(), name="detail"),
    path("<int:pk>/edit/", views.EvidenceUpdateView.as_view(), name="update"),
    path("<int:pk>/delete/", views.EvidenceDeleteView.as_view(), name="delete"),

    # Evaluator
    path("reviews/queue/", views.ReviewQueueListView.as_view(), name="review_queue"),
    path("reviews/<int:pk>/", views.EvidenceReviewView.as_view(), name="review"),
]
