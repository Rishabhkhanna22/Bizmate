from django.shortcuts import redirect, reverse
from django.views.generic.detail import DetailView
from hiring.helpers import UserIsAuthenticatedMixin
from hiring.helpers import UserIsAuthenticatedMixin


class HomeView(UserIsAuthenticatedMixin, DetailView):
    def get_object(self):
        if hasattr(self.request.user, "jobseeker"):
            return self.request.user.jobseeker
        else:
            return self.request.user.employer

    def get(self, request, *args, **kwargs):
        if self.request.user.is_staff:
            return redirect(reverse("admin_dashboard"))
        return super().get(request, *args, **kwargs)
