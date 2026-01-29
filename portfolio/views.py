from django.utils import timezone
from django.urls import reverse_lazy
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView
from django.views.generic.edit import FormView
from django.shortcuts import get_object_or_404
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib import messages
from django.core.exceptions import PermissionDenied

from .models import Evidence
from .forms import EvidenceForm, ReviewForm
from .mixins import OwnerRequiredMixin, EvaluatorRequiredMixin


# -------- Student side --------
class MyEvidenceListView(LoginRequiredMixin, ListView):
    model = Evidence
    template_name = "portfolio/my_evidence_list.html"
    context_object_name = "items"
    paginate_by = 10  # ✅ Pagination

    def get_queryset(self):
        return (
            Evidence.objects
            .filter(owner=self.request.user)
            .prefetch_related("skills")  # ✅ perf
            .select_related("reviewed_by")  # ✅ perf
            .order_by("-created_at")
        )


class EvidenceDetailView(LoginRequiredMixin, DetailView):
    model = Evidence
    template_name = "portfolio/evidence_detail.html"
    context_object_name = "item"

    def get_queryset(self):
        # pour éviter N+1 sur skills
        return Evidence.objects.prefetch_related("skills").select_related("owner", "reviewed_by")


class EvidenceCreateView(LoginRequiredMixin, CreateView):
    model = Evidence
    form_class = EvidenceForm
    template_name = "portfolio/evidence_form.html"
    success_url = reverse_lazy("portfolio:my_list")

    def form_valid(self, form):
        form.instance.owner = self.request.user
        messages.success(self.request, "✅ Preuve ajoutée avec succès.")
        return super().form_valid(form)


class EvidenceUpdateView(OwnerRequiredMixin, UpdateView):
    model = Evidence
    form_class = EvidenceForm
    template_name = "portfolio/evidence_form.html"
    success_url = reverse_lazy("portfolio:my_list")

    # ✅ Optionnel (recommandé): bloquer edit si APPROVED
    def dispatch(self, request, *args, **kwargs):
        obj = self.get_object()
        if obj.status == "APPROVED":
            raise PermissionDenied("Cette preuve est approuvée, modification interdite.")
        return super().dispatch(request, *args, **kwargs)

    def form_valid(self, form):
        messages.success(self.request, "✅ Preuve modifiée.")
        return super().form_valid(form)


class EvidenceDeleteView(OwnerRequiredMixin, DeleteView):
    model = Evidence
    template_name = "portfolio/evidence_confirm_delete.html"
    success_url = reverse_lazy("portfolio:my_list")

    # ✅ Optionnel (recommandé): bloquer delete si APPROVED
    def dispatch(self, request, *args, **kwargs):
        obj = self.get_object()
        if obj.status == "APPROVED":
            raise PermissionDenied("Cette preuve est approuvée, suppression interdite.")
        return super().dispatch(request, *args, **kwargs)

    def delete(self, request, *args, **kwargs):
        messages.success(self.request, "🗑️ Preuve supprimée.")
        return super().delete(request, *args, **kwargs)


# -------- Evaluator side --------
class ReviewQueueListView(EvaluatorRequiredMixin, ListView):
    model = Evidence
    template_name = "portfolio/review_queue.html"
    context_object_name = "items"
    paginate_by = 10  # ✅ Pagination

    def get_queryset(self):
        return (
            Evidence.objects
            .filter(status="PENDING")
            .select_related("owner")
            .prefetch_related("skills")
            .order_by("-created_at")
        )


class EvidenceReviewView(EvaluatorRequiredMixin, FormView):
    template_name = "portfolio/evidence_review.html"
    form_class = ReviewForm

    def dispatch(self, request, *args, **kwargs):
        self.item = get_object_or_404(
            Evidence.objects.select_related("owner").prefetch_related("skills"),
            pk=kwargs["pk"]
        )
        return super().dispatch(request, *args, **kwargs)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["item"] = self.item
        return ctx

    def get_initial(self):
        return {
            "status": self.item.status,
            "score": self.item.score,
            "feedback": self.item.feedback,
        }

    def form_valid(self, form):
        self.item.status = form.cleaned_data["status"]
        self.item.score = form.cleaned_data["score"]
        self.item.feedback = form.cleaned_data["feedback"]
        self.item.reviewed_by = self.request.user
        self.item.reviewed_at = timezone.now()
        self.item.save()

        messages.success(self.request, "✅ Review enregistrée.")
        return super().form_valid(form)

    def get_success_url(self):
        return reverse_lazy("portfolio:review_queue")
