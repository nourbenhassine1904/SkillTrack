from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin


class EvaluatorRequiredMixin(LoginRequiredMixin, UserPassesTestMixin):
    def test_func(self):
        u = self.request.user
        if u.is_staff:
            return True
        return hasattr(u, "profile") and u.profile.role == "EVALUATOR"
