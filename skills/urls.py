from django.urls import path
from . import views

app_name = "skills"

urlpatterns = [
    # Categories
    path("categories/", views.CategoryListView.as_view(), name="category_list"),
    path("categories/<int:pk>/", views.CategoryDetailView.as_view(), name="category_detail"),
    path("categories/create/", views.CategoryCreateView.as_view(), name="category_create"),
    path("categories/<int:pk>/edit/", views.CategoryUpdateView.as_view(), name="category_update"),
    path("categories/<int:pk>/delete/", views.CategoryDeleteView.as_view(), name="category_delete"),

    # Skills
    path("", views.SkillListView.as_view(), name="skill_list"),
    path("<int:pk>/", views.SkillDetailView.as_view(), name="skill_detail"),
    path("create/", views.SkillCreateView.as_view(), name="skill_create"),
    path("<int:pk>/edit/", views.SkillUpdateView.as_view(), name="skill_update"),
    path("<int:pk>/delete/", views.SkillDeleteView.as_view(), name="skill_delete"),
]
