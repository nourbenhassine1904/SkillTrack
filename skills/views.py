from django.shortcuts import render

# Create your views here.
from django.urls import reverse_lazy
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView
from django.contrib.auth.mixins import LoginRequiredMixin

from .models import SkillCategory, Skill
from .mixins import EvaluatorRequiredMixin


# --------- CATEGORIES ---------
class CategoryListView(LoginRequiredMixin, ListView):
    model = SkillCategory
    template_name = "skills/category_list.html"
    context_object_name = "categories"


class CategoryDetailView(LoginRequiredMixin, DetailView):
    model = SkillCategory
    template_name = "skills/category_detail.html"
    context_object_name = "category"


class CategoryCreateView(EvaluatorRequiredMixin, CreateView):
    model = SkillCategory
    fields = ["name", "description", "is_active"]
    template_name = "skills/category_form.html"
    success_url = reverse_lazy("skills:category_list")


class CategoryUpdateView(EvaluatorRequiredMixin, UpdateView):
    model = SkillCategory
    fields = ["name", "description", "is_active"]
    template_name = "skills/category_form.html"
    success_url = reverse_lazy("skills:category_list")


class CategoryDeleteView(EvaluatorRequiredMixin, DeleteView):
    model = SkillCategory
    template_name = "skills/category_confirm_delete.html"
    success_url = reverse_lazy("skills:category_list")


# --------- SKILLS ---------
class SkillListView(LoginRequiredMixin, ListView):
    model = Skill
    template_name = "skills/skill_list.html"
    context_object_name = "skills"
    paginate_by = 10

    def get_queryset(self):
        qs = Skill.objects.select_related("category").all()
        q = self.request.GET.get("q")
        if q:
            qs = qs.filter(name__icontains=q)
        return qs


class SkillDetailView(LoginRequiredMixin, DetailView):
    model = Skill
    template_name = "skills/skill_detail.html"
    context_object_name = "skill"


class SkillCreateView(EvaluatorRequiredMixin, CreateView):
    model = Skill
    fields = ["category", "name", "description", "kind", "is_active"]
    template_name = "skills/skill_form.html"
    success_url = reverse_lazy("skills:skill_list")


class SkillUpdateView(EvaluatorRequiredMixin, UpdateView):
    model = Skill
    fields = ["category", "name", "description", "kind", "is_active"]
    template_name = "skills/skill_form.html"
    success_url = reverse_lazy("skills:skill_list")


class SkillDeleteView(EvaluatorRequiredMixin, DeleteView):
    model = Skill
    template_name = "skills/skill_confirm_delete.html"
    success_url = reverse_lazy("skills:skill_list")
