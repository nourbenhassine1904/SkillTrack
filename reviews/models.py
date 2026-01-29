from django.db import models
from django.contrib.auth.models import User
from portfolio.models import Evidence


class Rubric(models.Model):
    name = models.CharField(max_length=120)
    description = models.TextField(blank=True, null=True)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return self.name


class RubricCriterion(models.Model):
    rubric = models.ForeignKey(Rubric, on_delete=models.CASCADE, related_name="criteria")
    label = models.CharField(max_length=120)
    max_points = models.DecimalField(max_digits=5, decimal_places=2, default=5)

    def __str__(self):
        return f"{self.rubric.name} - {self.label}"


class EvidenceReview(models.Model):
    evidence = models.OneToOneField(Evidence, on_delete=models.CASCADE, related_name="rubric_review")
    rubric = models.ForeignKey(Rubric, on_delete=models.PROTECT, related_name="reviews")

    evaluator = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name="rubric_reviews")
    status = models.CharField(max_length=20, default="PENDING")  # PENDING/APPROVED/REJECTED
    total_score = models.DecimalField(max_digits=6, decimal_places=2, default=0)
    feedback = models.TextField(blank=True, null=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"RubricReview({self.evidence_id}) - {self.status}"


class CriterionScore(models.Model):
    review = models.ForeignKey(EvidenceReview, on_delete=models.CASCADE, related_name="scores")
    criterion = models.ForeignKey(RubricCriterion, on_delete=models.PROTECT)
    points = models.DecimalField(max_digits=5, decimal_places=2, default=0)

    class Meta:
        unique_together = ("review", "criterion")

    def __str__(self):
        return f"{self.criterion.label}: {self.points}"
