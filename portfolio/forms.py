from django import forms
from .models import Evidence

class EvidenceForm(forms.ModelForm):
    class Meta:
        model = Evidence
        fields = ["title", "description", "url", "skills", "evidence_file"]
        widgets = {
            "skills": forms.CheckboxSelectMultiple()
        }

class ReviewForm(forms.ModelForm):
    class Meta:
        model = Evidence
        fields = ["status", "score", "feedback"]
