from decimal import Decimal

from django.contrib import messages
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone
from django.views import View
from django.views.generic import ListView

from portfolio.models import Evidence
from .mixins import EvaluatorRequiredMixin
from .models import Rubric, RubricCriterion, EvidenceReview, CriterionScore
from .forms import EvidenceReviewForm, CriterionScoreFormSet

# ✅ Étape 22 : notifications
from notifications.services import notify


class ReviewQueueView(EvaluatorRequiredMixin, ListView):
    model = Evidence
    template_name = "reviews/queue.html"  # canonical
    context_object_name = "items"
    paginate_by = 10

    def get_queryset(self):
        return (
            Evidence.objects.filter(status="PENDING")
            .select_related("owner", "reviewed_by")
            .prefetch_related("skills")
            .order_by("-created_at")
        )


class ReviewEvidenceView(EvaluatorRequiredMixin, View):
    template_name = "reviews/review.html"  # canonical

    def _get_active_rubric(self):
        return Rubric.objects.filter(is_active=True).first()

    def _ensure_scores_exist(self, review: EvidenceReview):
        """Crée 1 ligne CriterionScore par critère si manquante."""
        criteria = RubricCriterion.objects.filter(rubric=review.rubric).order_by("id")
        for c in criteria:
            CriterionScore.objects.get_or_create(
                review=review,
                criterion=c,
                defaults={"points": Decimal("0")},
            )
        return criteria

    def get(self, request, pk):
        evidence = get_object_or_404(
            Evidence.objects.select_related("owner", "reviewed_by").prefetch_related("skills"),
            pk=pk,
        )

        rubric = self._get_active_rubric()
        if not rubric:
            messages.error(request, "❌ Aucun Rubric actif. Créez-en un dans l’admin (Rubrics).")
            return redirect("reviews:queue")

        # Créer/charger review (1 review par Evidence)
        review, _ = EvidenceReview.objects.get_or_create(
            evidence=evidence,
            defaults={
                "rubric": rubric,
                "evaluator": request.user,
                "status": evidence.status or "PENDING",
                "feedback": evidence.feedback or "",
                "total_score": evidence.score or Decimal("0"),
            },
        )

        # Si rubric actif changé, on bascule la review sur le rubric actif
        if review.rubric_id != rubric.id:
            review.rubric = rubric
            review.save(update_fields=["rubric"])

        # Créer les lignes scores
        criteria = self._ensure_scores_exist(review)
        if not criteria.exists():
            messages.error(
                request,
                "❌ Le Rubric actif n’a aucun critère. Ajoutez des RubricCriteria dans l’admin."
            )
            return redirect("reviews:queue")

        review_form = EvidenceReviewForm(instance=review)

        qs = (
            CriterionScore.objects.filter(review=review)
            .select_related("criterion")
            .order_by("criterion__id")
        )
        formset = CriterionScoreFormSet(queryset=qs)

        return render(
            request,
            self.template_name,
            {
                "evidence": evidence,
                "review": review,
                "review_form": review_form,
                "formset": formset,
            },
        )

    @transaction.atomic
    def post(self, request, pk):
        evidence = get_object_or_404(
            Evidence.objects.select_related("owner", "reviewed_by"),
            pk=pk,
        )
        review = get_object_or_404(EvidenceReview, evidence=evidence)

        review_form = EvidenceReviewForm(request.POST, instance=review)

        qs = (
            CriterionScore.objects.filter(review=review)
            .select_related("criterion")
            .order_by("criterion__id")
        )
        formset = CriterionScoreFormSet(request.POST, queryset=qs)

        if not (review_form.is_valid() and formset.is_valid()):
            messages.error(request, "❌ Erreur : vérifiez les champs (points / status / feedback).")
            return render(
                request,
                self.template_name,
                {
                    "evidence": evidence,
                    "review": review,
                    "review_form": review_form,
                    "formset": formset,
                },
            )

        # Sauvegarde des points (avec clamp 0..max_points)
        total = Decimal("0")
        score_objs = formset.save(commit=False)

        for obj in score_objs:
            maxp = obj.criterion.max_points

            if obj.points is None:
                obj.points = Decimal("0")

            # clamp
            if obj.points < 0:
                obj.points = Decimal("0")
            if obj.points > maxp:
                obj.points = maxp

            obj.save()
            total += obj.points

        # Enregistrer review
        review = review_form.save(commit=False)
        review.total_score = total
        review.evaluator = request.user
        review.reviewed_at = timezone.now()  # si votre modèle a ce champ
        review.save()

        # ✅ Sync vers Evidence (système principal)
        evidence.status = review.status
        evidence.score = total
        evidence.feedback = review.feedback
        evidence.reviewed_by = request.user
        evidence.reviewed_at = timezone.now()
        evidence.save()

        # ✅ Étape 22 : envoyer notification à l'étudiant
        notify(
            user=evidence.owner,
            notif_type="REVIEW_DONE",
            title="✅ Votre preuve a été évaluée",
            message=f"Statut: {evidence.status} | Score: {evidence.score if evidence.score is not None else '—'}",
            url=reverse("portfolio:detail", args=[evidence.pk]),
        )

        messages.success(request, "✅ Évaluation enregistrée (Rubric) + notification envoyée.")
        return redirect("reviews:queue")
