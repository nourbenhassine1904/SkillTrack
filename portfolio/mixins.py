from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin

class OwnerRequiredMixin(LoginRequiredMixin, UserPassesTestMixin):
    def test_func(self):
        obj = self.get_object()
        return obj.owner == self.request.user

class EvaluatorRequiredMixin(LoginRequiredMixin, UserPassesTestMixin):
    def test_func(self):
        user = self.request.user
        if user.is_staff:
            return True
        return hasattr(user, "profile") and user.profile.role == "EVALUATOR"
