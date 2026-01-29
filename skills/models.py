from django.db import models

class SkillCategory(models.Model):
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True, null=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name


class Skill(models.Model):
    category = models.ForeignKey(
        SkillCategory,
        on_delete=models.CASCADE,
        related_name="skills"
    )
    name = models.CharField(max_length=120)
    description = models.TextField(blank=True, null=True)

    # Tech / Soft / Tool (optionnel mais “impression prof”)
    kind = models.CharField(
        max_length=20,
        choices=[
            ("TECH", "Tech"),
            ("SOFT", "Soft Skill"),
            ("TOOL", "Tool"),
        ],
        default="TECH"
    )

    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("category", "name")
        ordering = ["category__name", "name"]

    def __str__(self):
        return f"{self.name} ({self.category.name})"
