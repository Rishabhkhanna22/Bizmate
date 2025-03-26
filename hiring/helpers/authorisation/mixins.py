from django.urls import reverse
from django.shortcuts import redirect
from django.contrib import messages
from django.contrib.auth.views import redirect_to_login
from django.contrib.auth.mixins import UserPassesTestMixin

from hiring.models import Employer, Jobseeker


class UserIsAuthenticatedMixin(UserPassesTestMixin):
    """Class for handling users accessing pages they don't have permissions for."""
    def test_func(self):
        return self.request.user.is_authenticated

    def handle_no_permission(self):
        """Redirect users without permissions to home."""
        if self.request.user.is_authenticated:
            messages.error(self.request, "You do not have permission to view that page.")
            return redirect(reverse("home"))
        messages.error(self.request, "Please log in to view that page.")
        return redirect_to_login(self.request.get_full_path())


class UserIsNotAuthenticatedMixin(UserIsAuthenticatedMixin):
    """Class for restricting CBVs to only unauthenticated users."""
    def test_func(self):
        return not super().test_func()


class UserIsEmployerMixin(UserIsAuthenticatedMixin):
    """Class for restricting CBVs to only employers."""
    def test_func(self):
        return super().test_func() and hasattr(self.request.user, "employer")


class UserIsNotEmployerMixin(UserIsAuthenticatedMixin):
    """Class for restricting CBVs to only non employers (not including unauthenticated users)."""
    def test_func(self):
        return super().test_func() and not hasattr(self.request.user, "employer")


class UserIsJobseekerMixin(UserIsAuthenticatedMixin):
    """Class for restricting CBVs to only job seekers."""
    def test_func(self):
        return super().test_func() and hasattr(self.request.user, "jobseeker")


class UserIsNotJobseekerMixin(UserIsAuthenticatedMixin):
    """Class for restricting CBVs to only non job seekers (not including unauthenticated users)."""
    def test_func(self):
        return super().test_func() and not hasattr(self.request.user, "jobseeker")

class UserIsAdminMixin(UserIsAuthenticatedMixin):
    """Class for restricting CBVs to only admin users."""
    def test_func(self):
        return super().test_func() and self.request.user.is_staff