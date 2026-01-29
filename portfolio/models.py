from django.db import models
from django.contrib.auth.models import User
from skills.models import Skill
from django.core.validators import FileExtensionValidator


class Evidence(models.Model):
    class Status(models.TextChoices):
        PENDING = "PENDING", "Pending"
        APPROVED = "APPROVED", "Approved"
        REJECTED = "REJECTED", "Rejected"

    owner = models.ForeignKey(User, on_delete=models.CASCADE, related_name="evidences")

    title = models.CharField(max_length=150)
    description = models.TextField(blank=True, null=True)
    url = models.URLField(blank=True, null=True)

    skills = models.ManyToManyField(Skill, related_name="evidences")

    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PENDING)

    # Review (par Evaluator)
    reviewed_by = models.ForeignKey(
        User, on_delete=models.SET_NULL, null=True, blank=True, related_name="reviewed_evidences"
    )
    score = models.DecimalField(max_digits=4, decimal_places=2, null=True, blank=True)  # ex: 0.00 → 20.00
    feedback = models.TextField(blank=True, null=True)
    reviewed_at = models.DateTimeField(null=True, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    evidence_file = models.FileField(
    upload_to="evidences/",
    blank=True,
    null=True,
    validators=[FileExtensionValidator(allowed_extensions=["pdf", "png", "jpg", "jpeg", "zip"])],
    )


    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.title} - {self.owner.username}"
