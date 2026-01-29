from django.contrib import admin
from .models import Evidence

@admin.register(Evidence)
class EvidenceAdmin(admin.ModelAdmin):
    list_display = ("title", "owner", "status", "score", "reviewed_by", "created_at")
    list_filter = ("status",)
    search_fields = ("title", "owner__username")
    filter_horizontal = ("skills",)
