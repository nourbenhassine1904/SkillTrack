from django.db import models
from django.contrib.auth.models import User

class Profile(models.Model):
    class Role(models.TextChoices):
        STUDENT = "STUDENT", "Student"
        EVALUATOR = "EVALUATOR", "Evaluator"

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="profile")
    role = models.CharField(max_length=20, choices=Role.choices, default=Role.STUDENT)

    bio = models.TextField(blank=True, null=True)
    major = models.CharField(max_length=120, blank=True, null=True)  # spécialité
    level = models.IntegerField(default=1)  # niveau (1..5 par ex)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} ({self.role})"
