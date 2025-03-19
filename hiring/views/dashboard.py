from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render, reverse
from django.contrib.auth.mixins import LoginRequiredMixin
from django.views.generic.detail import DetailView

from hiring.models import Application
from hiring.helpers import UserIsJobseekerMixin

@login_required
def dashboard(request):
    jobseeker = getattr(request.user, 'jobseeker', None)
    applications = Application.objects.filter(jobseeker=jobseeker).select_related('job_posting') if jobseeker else Application.objects.none()

    status_filter = request.GET.get('status', None)
    sort_order = request.GET.get('sort', 'newest')
    applications = applications.filter(status=status_filter) if status_filter else applications
    applications = applications.order_by('-applied_at') if sort_order == 'newest' else applications.order_by('applied_at')
    return render(request, 'dashboard.html', {'applications': applications})


class DashboardView(LoginRequiredMixin, DetailView):
    def get_object(self):
        if hasattr(self.request.user, "jobseeker"):
            return self.request.user.jobseeker
        else:
            return self.request.user.employer

    def get(self, request, *args, **kwargs):
        if self.request.user.is_staff:
            return redirect(reverse("admin_dashboard"))
        return super().get(request, *args, **kwargs)
