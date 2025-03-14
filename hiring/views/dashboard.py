from django.contrib.auth.decorators import login_required
from django.shortcuts import render
from hiring.models import Application

@login_required
def dashboard(request):
    jobseeker = getattr(request.user, 'jobseeker', None)
    applications = Application.objects.filter(jobseeker=jobseeker).select_related('job_posting') if jobseeker else Application.objects.none()

    status_filter = request.GET.get('status', None)
    sort_order = request.GET.get('sort', 'newest')
    applications = applications.filter(status=status_filter) if status_filter else applications
    applications = applications.order_by('-applied_at') if sort_order == 'newest' else applications.order_by('applied_at')
    return render(request, 'dashboard.html', {'applications': applications})
