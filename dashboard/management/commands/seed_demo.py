# dashboard/management/commands/seed_demo.py
from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from django.db import transaction
from django.utils import timezone

from accounts.models import Profile
from skills.models import SkillCategory, Skill
from portfolio.models import Evidence
from notifications.models import Notification

# ✅ Adaptez si votre Comment model est ailleurs
from comments.models import Comment


def ensure_profile(user: User, role: str):
    profile, _ = Profile.objects.get_or_create(user=user)
    profile.role = role
    profile.save()
    return profile


class Command(BaseCommand):
    help = "Seed DEMO data (new users, skills, evidences, comments, notifications) - different from seed.py"

    @transaction.atomic
    def handle(self, *args, **options):
        now = timezone.now()

        # -----------------------------
        # 1) New Users + Profiles (différents de student1/evaluator1)
        # -----------------------------
        student2, _ = User.objects.get_or_create(
            username="student2",
            defaults={"email": "student2@mail.com"},
        )
        student2.set_password("student2345")
        student2.save()
        ensure_profile(student2, "STUDENT")

        student3, _ = User.objects.get_or_create(
            username="student3",
            defaults={"email": "student3@mail.com"},
        )
        student3.set_password("student3456")
        student3.save()
        ensure_profile(student3, "STUDENT")

        evaluator2, _ = User.objects.get_or_create(
            username="evaluator2",
            defaults={"email": "evaluator2@mail.com"},
        )
        evaluator2.set_password("evaluator2345")
        evaluator2.save()
        ensure_profile(evaluator2, "EVALUATOR")

        # -----------------------------
        # 2) New Categories
        # -----------------------------
        cat_web, _ = SkillCategory.objects.get_or_create(
            name="Web",
            defaults={"description": "Compétences Web"},
        )
        cat_data, _ = SkillCategory.objects.get_or_create(
            name="Data",
            defaults={"description": "Compétences Data"},
        )
        cat_soft, _ = SkillCategory.objects.get_or_create(
            name="Soft+",
            defaults={"description": "Soft skills avancées"},
        )

        # -----------------------------
        # 3) New Skills (différentes)
        # -----------------------------
        django_skill, _ = Skill.objects.get_or_create(
            category=cat_web, name="Django", defaults={"kind": "TECH"}
        )
        api_skill, _ = Skill.objects.get_or_create(
            category=cat_web, name="REST API", defaults={"kind": "TECH"}
        )
        git_skill, _ = Skill.objects.get_or_create(
            category=cat_web, name="Git", defaults={"kind": "TECH"}
        )

        pandas_skill, _ = Skill.objects.get_or_create(
            category=cat_data, name="Pandas", defaults={"kind": "TECH"}
        )
        viz_skill, _ = Skill.objects.get_or_create(
            category=cat_data, name="Data Viz", defaults={"kind": "TECH"}
        )

        speaking_skill, _ = Skill.objects.get_or_create(
            category=cat_soft, name="Public Speaking", defaults={"kind": "SOFT"}
        )
        problem_skill, _ = Skill.objects.get_or_create(
            category=cat_soft, name="Problem Solving", defaults={"kind": "SOFT"}
        )

        # -----------------------------
        # 4) New Evidences (PENDING / APPROVED / REJECTED)
        # -----------------------------
        # A) Student2 - PENDING avec skills
        e_pending, _ = Evidence.objects.get_or_create(
            owner=student2,
            title="TP Django – Auth + Permissions",
            defaults={
                "description": "Implémentation login/logout + permissions + tests.",
                "status": "PENDING",
                "created_at": now,
            },
        )
        e_pending.skills.set([django_skill, git_skill])

        # B) Student2 - APPROVED
        e_ok, _ = Evidence.objects.get_or_create(
            owner=student2,
            title="Mini-projet API – CRUD Books",
            defaults={
                "description": "API REST + endpoints CRUD + documentation.",
                "status": "APPROVED",
                "score": "18.00",
                "feedback": "Très bon travail, endpoints clairs et bien structurés.",
                "reviewed_by": evaluator2,
                "reviewed_at": now,
            },
        )
        e_ok.skills.set([api_skill, django_skill, git_skill])

        # C) Student3 - REJECTED
        e_no, _ = Evidence.objects.get_or_create(
            owner=student3,
            title="Présentation orale – Sujet Data",
            defaults={
                "description": "Slides + explication du dataset, manque de résultats/justifs.",
                "status": "REJECTED",
                "score": "10.50",
                "feedback": "Manque une analyse plus concrète + des figures.",
                "reviewed_by": evaluator2,
                "reviewed_at": now,
            },
        )
        e_no.skills.set([speaking_skill, viz_skill])

        # D) Student3 - PENDING sans skill (pour tester le message “Aucune skill associée…”)
        # ✅ possible seulement si votre ManyToMany skills a blank=True (recommandé)
        e_empty, _ = Evidence.objects.get_or_create(
            owner=student3,
            title="Attestation présence (séminaire)",
            defaults={
                "description": "Document attestant la présence au séminaire.",
                "status": "PENDING",
                "created_at": now,
            },
        )
        # On ne met pas de skills -> e_empty.skills.set([]) implicite

        # -----------------------------
        # 5) Comments (public + interne)
        # -----------------------------
        # Comments sur e_pending
        Comment.objects.get_or_create(
            evidence=e_pending,
            author=student2,
            body="J’ai ajouté le PDF du TP + le lien GitHub dans la preuve.",
            defaults={"is_internal": False, "created_at": now},
        )
        Comment.objects.get_or_create(
            evidence=e_pending,
            author=evaluator2,
            body="Merci ! Je vais vérifier la partie permissions.",
            defaults={"is_internal": False, "created_at": now},
        )
        Comment.objects.get_or_create(
            evidence=e_pending,
            author=evaluator2,
            body="Note interne: vérifier tests unitaires et couverture.",
            defaults={"is_internal": True, "created_at": now},
        )

        # Comments sur e_no
        Comment.objects.get_or_create(
            evidence=e_no,
            author=evaluator2,
            body="Il manque des résultats chiffrés + figures.",
            defaults={"is_internal": False, "created_at": now},
        )
        Comment.objects.get_or_create(
            evidence=e_no,
            author=student3,
            body="Ok, je vais ajouter des graphiques et un notebook.",
            defaults={"is_internal": False, "created_at": now},
        )

        # -----------------------------
        # 6) Notifications (unread/read)
        # -----------------------------
        # Notif: evaluator2 reçoit une notif quand une nouvelle preuve est en attente
        Notification.objects.get_or_create(
            user=evaluator2,
            notif_type="SYSTEM",
            title="Nouvelle preuve en attente",
            defaults={
                "message": f"Une nouvelle preuve PENDING a été déposée par {student2.username}.",
                "url": "/reviews/queue/",
                "is_read": False,
                "created_at": now,
            },
        )

        # Notif: student2 reçoit une notif pour preuve évaluée
        Notification.objects.get_or_create(
            user=student2,
            notif_type="REVIEW_DONE",
            title="Preuve évaluée: Mini-projet API",
            defaults={
                "message": "Ton mini-projet API a été validé (APPROVED).",
                "url": f"/portfolio/{e_ok.pk}/",
                "is_read": False,
                "created_at": now,
            },
        )

        # Notif lue pour student3 (pour tester badge qui change)
        Notification.objects.get_or_create(
            user=student3,
            notif_type="SYSTEM",
            title="Bienvenue sur SkillTrack",
            defaults={
                "message": "Pense à déposer tes preuves et à lier des skills.",
                "url": "/portfolio/mine/",
                "is_read": True,
                "created_at": now,
            },
        )

        self.stdout.write(self.style.SUCCESS("✅ seed_demo terminé !"))
        self.stdout.write(self.style.SUCCESS("Users DEMO: student2/student2345 | student3/student3456 | evaluator2/evaluator2345"))
        self.stdout.write(self.style.SUCCESS("✔ Evidences + Comments + Notifications ajoutés"))
