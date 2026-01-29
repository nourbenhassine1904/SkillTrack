from django import forms
from django.forms import modelformset_factory
from .models import EvidenceReview, CriterionScore


class EvidenceReviewForm(forms.ModelForm):
    class Meta:
        model = EvidenceReview
        fields = ["status", "feedback"]
        widgets = {
            "feedback": forms.Textarea(attrs={"rows": 3}),
        }


CriterionScoreFormSet = modelformset_factory(
    CriterionScore,
    fields=("points",),
    extra=0,
)
