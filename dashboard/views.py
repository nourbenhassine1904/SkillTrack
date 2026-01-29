import csv
from django.db.models import Count, Avg
from django.http import HttpResponse
from django.shortcuts import get_object_or_404
from django.views.generic import TemplateView, View
from django.contrib.auth.models import User
from django.contrib.auth.mixins import LoginRequiredMixin

from portfolio.models import Evidence
from skills.models import Skill
from notifications.models import Notification  # pour notif_unread


def is_evaluator(user):
    return user.is_staff or (hasattr(user, "profile") and user.profile.role == "EVALUATOR")


class HomeDashboardView(LoginRequiredMixin, TemplateView):
    """
    Dashboard séparé par rôle :
    - Student   -> dashboard/home_student.html
    - Evaluator -> dashboard/home_evaluator.html
    """

    def get_template_names(self):
        if is_evaluator(self.request.user):
            return ["dashboard/home_evaluator.html"]
        return ["dashboard/home_student.html"]

    def _build_charts_context(self, evidences_qs):
        """
        Construit les données nécessaires à Chart.js à partir d'un queryset Evidence.
        """
        pending = evidences_qs.filter(status="PENDING").count()
        approved = evidences_qs.filter(status="APPROVED").count()
        rejected = evidences_qs.filter(status="REJECTED").count()

        status_labels = ["PENDING", "APPROVED", "REJECTED"]
        status_values = [pending, approved, rejected]

        # ⚠️ Chez vous, le related_name de Skill <-> Evidence est "evidences"
        top_skills = (
            Skill.objects
            .filter(evidences__in=evidences_qs)
            .annotate(cnt=Count("evidences", distinct=True))
            .order_by("-cnt", "name")[:8]
        )

        skills_labels = [s.name for s in top_skills]
        skills_values = [s.cnt for s in top_skills]

        return {
            "status_labels": status_labels,
            "status_values": status_values,
            "skills_labels": skills_labels,
            "skills_values": skills_values,
        }

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        user = self.request.user
        eval_mode = is_evaluator(user)

        # --------------------------
        # STUDENT DASHBOARD
        # --------------------------
        if not eval_mode:
            my_qs = Evidence.objects.filter(owner=user).order_by("-created_at")

            ctx.update({
                "my_total": my_qs.count(),
                "my_pending": my_qs.filter(status="PENDING").count(),
                "my_approved": my_qs.filter(status="APPROVED").count(),
                "notif_unread": Notification.objects.filter(user=user, is_read=False).count(),
                "my_latest": my_qs[:6],
            })

            # ✅ IMPORTANT : données graphiques (student)
            ctx.update(self._build_charts_context(my_qs))
            return ctx

        # --------------------------
        # EVALUATOR DASHBOARD
        # --------------------------
        all_qs = Evidence.objects.all().select_related("owner").order_by("-created_at")

        pending_qs = all_qs.filter(status="PENDING")
        approved_qs = all_qs.filter(status="APPROVED")
        rejected_qs = all_qs.filter(status="REJECTED")

        ctx.update({
            "pending_count": pending_qs.count(),
            "approved_count": approved_qs.count(),
            "rejected_count": rejected_qs.count(),
            "total_evidences": all_qs.count(),
            "pending_list": pending_qs[:6],
        })

        # ✅ IMPORTANT : données graphiques (evaluator global)
        ctx.update(self._build_charts_context(all_qs))
        return ctx


class StudentReportView(LoginRequiredMixin, TemplateView):
    template_name = "dashboard/student_report.html"

    def dispatch(self, request, *args, **kwargs):
        username = kwargs["username"]
        if not is_evaluator(request.user) and request.user.username != username:
            from django.core.exceptions import PermissionDenied
            raise PermissionDenied("Accès refusé.")
        return super().dispatch(request, *args, **kwargs)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        user = get_object_or_404(User, username=kwargs["username"])
        qs = Evidence.objects.filter(owner=user).prefetch_related("skills").order_by("-created_at")

        total = qs.count()
        pending = qs.filter(status="PENDING").count()
        approved = qs.filter(status="APPROVED").count()
        rejected = qs.filter(status="REJECTED").count()
        avg_score = qs.filter(status="APPROVED").aggregate(a=Avg("score"))["a"]

        top_skills = (
            Skill.objects
            .filter(evidences__owner=user)
            .annotate(cnt=Count("evidences", distinct=True))
            .order_by("-cnt", "name")[:10]
        )

        weak_skills = (
            Skill.objects
            .filter(evidences__owner=user, evidences__status="REJECTED")
            .annotate(cnt=Count("evidences", distinct=True))
            .order_by("-cnt", "name")[:5]
        )

        ctx.update({
            "student": user,
            "items": qs,
            "stats": {
                "total": total,
                "pending": pending,
                "approved": approved,
                "rejected": rejected,
                "avg_score": float(avg_score) if avg_score is not None else None,
            },
            "top_skills": top_skills,
            "weak_skills": weak_skills,
        })
        return ctx


class StudentReportCSVView(LoginRequiredMixin, View):
    def dispatch(self, request, *args, **kwargs):
        username = kwargs["username"]
        if not is_evaluator(request.user) and request.user.username != username:
            from django.core.exceptions import PermissionDenied
            raise PermissionDenied("Accès refusé.")
        return super().dispatch(request, *args, **kwargs)

    def get(self, request, username):
        user = get_object_or_404(User, username=username)
        qs = Evidence.objects.filter(owner=user).prefetch_related("skills").order_by("-created_at")

        response = HttpResponse(content_type="text/csv")
        response["Content-Disposition"] = f'attachment; filename="report_{username}.csv"'

        writer = csv.writer(response)
        writer.writerow(["Title", "Status", "Score", "Reviewed At", "Skills", "URL"])

        for e in qs:
            skills = ", ".join([s.name for s in e.skills.all()])
            writer.writerow([
                e.title,
                e.status,
                e.score if e.score is not None else "",
                e.reviewed_at.strftime("%Y-%m-%d %H:%M") if e.reviewed_at else "",
                skills,
                e.url or "",
            ])

        return response
