from django.contrib import admin
from .models import Profile

@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ("user", "role", "major", "level")
    list_filter = ("role",)
    search_fields = ("user__username",)
