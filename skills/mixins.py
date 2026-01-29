from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin

class EvaluatorRequiredMixin(LoginRequiredMixin, UserPassesTestMixin):
    """
    Autorise uniquement:
    - admin (is_staff)
    - user.profile.role == 'EVALUATOR'
    """
    def test_func(self):
        user = self.request.user
        if user.is_staff:
            return True
        return hasattr(user, "profile") and user.profile.role == "EVALUATOR"
