from django.contrib import admin
from .models import Rubric, RubricCriterion, EvidenceReview, CriterionScore


class RubricCriterionInline(admin.TabularInline):
    model = RubricCriterion
    extra = 1


@admin.register(Rubric)
class RubricAdmin(admin.ModelAdmin):
    list_display = ("name", "is_active")
    list_filter = ("is_active",)
    search_fields = ("name",)
    inlines = [RubricCriterionInline]


@admin.register(EvidenceReview)
class EvidenceReviewAdmin(admin.ModelAdmin):
    list_display = ("evidence", "evaluator", "status", "total_score", "created_at")
    list_filter = ("status",)
    search_fields = ("evidence__title", "evaluator__username")


@admin.register(CriterionScore)
class CriterionScoreAdmin(admin.ModelAdmin):
    list_display = ("review", "criterion", "points")
    search_fields = ("review__evidence__title", "criterion__label")
