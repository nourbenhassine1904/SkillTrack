from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from django.utils import timezone

from accounts.models import Profile
from skills.models import SkillCategory, Skill
from portfolio.models import Evidence
from reviews.models import Rubric, RubricCriterion


class Command(BaseCommand):
    help = "Seed demo data for SkillTrack (users, skills, evidences, rubric + criteria)"

    def handle(self, *args, **options):
        now = timezone.now()

        # -----------------------------
        # 1) Users + Profiles
        # -----------------------------
        student, _ = User.objects.get_or_create(
            username="student1",
            defaults={"email": "student1@mail.com"},
        )
        student.set_password("student1234")
        student.save()

        evaluator, _ = User.objects.get_or_create(
            username="evaluator1",
            defaults={"email": "evaluator1@mail.com"},
        )
        evaluator.set_password("evaluator1234")
        evaluator.save()

        # Assurer que les profiles existent + rôles
        student_profile, _ = Profile.objects.get_or_create(user=student)
        # (optionnel) student_profile.role = "STUDENT"
        student_profile.save()

        evaluator_profile, _ = Profile.objects.get_or_create(user=evaluator)
        evaluator_profile.role = "EVALUATOR"
        evaluator_profile.save()

        # -----------------------------
        # 2) Categories
        # -----------------------------
        cat_tech, _ = SkillCategory.objects.get_or_create(
            name="Tech",
            defaults={"description": "Compétences techniques"},
        )
        cat_soft, _ = SkillCategory.objects.get_or_create(
            name="Soft Skills",
            defaults={"description": "Compétences humaines"},
        )

        # -----------------------------
        # 3) Skills
        # -----------------------------
        python_skill, _ = Skill.objects.get_or_create(
            category=cat_tech,
            name="Python",
            defaults={"kind": "TECH"},
        )
        sql_skill, _ = Skill.objects.get_or_create(
            category=cat_tech,
            name="SQL",
            defaults={"kind": "TECH"},
        )
        comm_skill, _ = Skill.objects.get_or_create(
            category=cat_soft,
            name="Communication",
            defaults={"kind": "SOFT"},
        )
        team_skill, _ = Skill.objects.get_or_create(
            category=cat_soft,
            name="Teamwork",
            defaults={"kind": "SOFT"},
        )

        # -----------------------------
        # 4) Rubric + Criteria (IMPORTANT)
        # -----------------------------
        # Désactiver tous les rubrics actifs existants (évite conflit)
        Rubric.objects.filter(is_active=True).update(is_active=False)

        rubric, _ = Rubric.objects.get_or_create(
            name="Rubric Général",
            defaults={
                "description": "Barème standard pour évaluer les preuves.",
                "is_active": True,
            },
        )
        # Forcer actif (même si déjà existant)
        rubric.is_active = True
        rubric.save()

        # Créer/assurer les critères
        criteria_data = [
            ("Clarté", 5),
            ("Preuve", 5),
            ("Complexité", 5),
            ("Impact", 5),
        ]
        for label, max_points in criteria_data:
            RubricCriterion.objects.get_or_create(
                rubric=rubric,
                label=label,
                defaults={"max_points": max_points},
            )

        # -----------------------------
        # 5) Evidences: PENDING / APPROVED / REJECTED
        # -----------------------------
        e1, _ = Evidence.objects.get_or_create(
            owner=student,
            title="Projet Django - SkillTrack",
            defaults={
                "description": "Preuve: repo + fonctionnalités",
                "status": "PENDING",
            },
        )
        e1.skills.set([python_skill, sql_skill])

        e2, _ = Evidence.objects.get_or_create(
            owner=student,
            title="Certificat SQL",
            defaults={
                "description": "Certificat de formation SQL",
                "status": "APPROVED",
                "score": "17.50",
                "feedback": "Bonne preuve, skills bien démontrées.",
                "reviewed_by": evaluator,
                "reviewed_at": now,
            },
        )
        e2.skills.set([sql_skill])

        e3, _ = Evidence.objects.get_or_create(
            owner=student,
            title="Participation Hackathon",
            defaults={
                "description": "Preuve: participation + présentation",
                "status": "REJECTED",
                "score": "9.00",
                "feedback": "Il manque un lien / résultat concret.",
                "reviewed_by": evaluator,
                "reviewed_at": now,
            },
        )
        e3.skills.set([comm_skill, team_skill])

        self.stdout.write(self.style.SUCCESS("✅ Seed terminé !"))
        self.stdout.write(self.style.SUCCESS("Login demo: student1/student1234 | evaluator1/evaluator1234"))
        self.stdout.write(self.style.SUCCESS("Rubric actif: Rubric Général + 4 critères"))
