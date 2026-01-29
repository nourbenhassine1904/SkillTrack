from django.urls import path
from .views import HomeDashboardView, StudentReportView, StudentReportCSVView

app_name = "dashboard"

urlpatterns = [
    path("", HomeDashboardView.as_view(), name="home"),
    path("report/<str:username>/", StudentReportView.as_view(), name="student_report"),
    path("report/<str:username>/csv/", StudentReportCSVView.as_view(), name="student_report_csv"),
]
