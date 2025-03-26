from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Q, F
from django.shortcuts import render, redirect, get_object_or_404
from django.views.generic.list import ListView
from django.views.generic.detail import DetailView
from django.views.generic.base import RedirectView
from django.utils.timezone import now
from django.urls import reverse
from django.utils.decorators import method_decorator
from hiring.forms import JobseekerProfileForm, FilterApplicationsForm
from hiring.models import Jobseeker, Employer, JobPosting, Application
from hiring.helpers import redirect_if_user_not_employer, redirect_if_user_not_jobseeker, UserIsJobseekerMixin, UserIsEmployerMixin
from hiring.helpers.notification import create_application_status_change_notification

@login_required
@redirect_if_user_not_jobseeker
def apply_for_job(request, job_id):
    job = get_object_or_404(JobPosting, id=job_id)
    jobseeker = get_object_or_404(Jobseeker, user=request.user)

    if Application.objects.filter(jobseeker=jobseeker, job_posting=job).exists():
        messages.info(request, "You have already applied for this job.")
        return redirect('job_detail', pk=job_id)

    if request.method == "POST":
        profile_form = JobseekerProfileForm(request.POST, request.FILES, instance=jobseeker)
        if profile_form.is_valid():
            profile_form.save()
            Application.objects.create(
                jobseeker=jobseeker,
                job_posting=job,
                applied_at=now(),
                status="AP"
            )
            messages.success(request, "Your application has been submitted successfully.")
            return redirect('job_detail', pk=job_id)
    else:
        profile_form = JobseekerProfileForm(instance=jobseeker)

    return render(request, 'apply_for_job.html', {'profile_form': profile_form, 'job': job,})


@login_required
@redirect_if_user_not_employer
def job_applicants(request, job_id):
    job = get_object_or_404(JobPosting, id=job_id, created_by=request.user)
    applications = job.application_set.all()
    return render(request, 'applicants.html', {'job': job, 'applications': applications})


@login_required
def view_applicants(request):
    """Display all applications for jobs created by the logged-in employer with search and sorting."""

    employer = get_object_or_404(Employer, user=request.user)
    job_postings = JobPosting.objects.filter(company=employer.company_name)
    applications = Application.objects.filter(job_posting__in=job_postings).select_related('jobseeker', 'job_posting', 'jobseeker__user')

    query = request.GET.get("query", "").strip()
    if query:
        applications = applications.filter(
            Q(jobseeker__user__first_name__icontains=query) |
            Q(jobseeker__user__last_name__icontains=query) |
            Q(job_posting__title__icontains=query)
        )

    job_id = request.GET.get("job_id")
    if job_id:
        applications = applications.filter(job_posting_id=job_id)

    status = request.GET.get("status")
    if status:
        applications = applications.filter(status=status)

    sort_by = request.GET.get("sort", "date")
    order = request.GET.get("order", "desc")

    sort_mapping = {
        "name": "jobseeker__user__first_name",
        "job": "job_posting__title",
        "status": "status",
        "date": "applied_at"
    }

    if sort_by in sort_mapping:
        field = sort_mapping[sort_by]
        if order == "asc":
            applications = applications.order_by(F(field).asc())
        else:
            applications = applications.order_by(F(field).desc())

    return render(request, 'view_applicants.html', {
        "applications": applications,
        "job_postings": job_postings,
        "query": query,
        "selected_job": job_id,
        "selected_status": status,
        "filters": True,
        "sort_by": sort_by,
        "order": order,
    })

class ApplicationDetailView(UserIsEmployerMixin, DetailView):
    model = Application
    context_object_name = "application"
    template_name = "view_application.html"

    def get_queryset(self):
        return super().get_queryset().filter(
            job_posting__in=self.request.user.employer.company_name.jobposting_set.all()
            )

    def get_object(self):
        application = super().get_object()
        if application.status == Application.Status.APPLIED:
            application.status = Application.Status.UNDER_REVIEW
            application.save()
            create_application_status_change_notification(application)
        return application

class EmployerInteractApplicationView(RedirectView):
    """Not intended to be used directly, but as a base view for accepting and rejecting applications"""
    application_status = Application.Status.APPLIED
    success_message = "Application has been interacted with successfully"

    @method_decorator(login_required, name="dispatch")
    @method_decorator(redirect_if_user_not_employer, name="dispatch")
    def dispatch(self, request, *args, **kwargs):
        self._get_application()
        self.application.status = self.application_status
        self.application.save()
        create_application_status_change_notification(self.application)
        messages.success(request, self.success_message)
        return super().dispatch(request, *args, **kwargs)

    def get_redirect_url(self, *args, **kwargs):
        return reverse("view_applicants")

    def _get_application(self):
        self.application = get_object_or_404(
            Application,
            id=self.kwargs["application_id"],
            job_posting__in=self.request.user.employer.company_name.jobposting_set.all()
        )


class AcceptApplicationView(EmployerInteractApplicationView):
    application_status = Application.Status.OFFERED
    success_message = "Application has been accepted."

class RejectApplicationView(EmployerInteractApplicationView):
    application_status = Application.Status.REJECTED
    success_message = "Application has been rejected."

@login_required
@redirect_if_user_not_employer
def schedule_interview(request, application_id):
    """Schedule an interview by entering a video link or physical location along with date and time."""
    application = get_object_or_404(Application, id=application_id)

    if request.method == "POST":
        interview_link = request.POST.get("interview_link", "").strip()
        interview_location = request.POST.get("interview_location", "").strip()
        interview_date = request.POST.get("interview_date", "").strip()
        interview_time = request.POST.get("interview_time", "").strip()

        if not (interview_link or interview_location):
            messages.error(request, "You must enter either a video link or a location.")
        elif not interview_date or not interview_time:
            messages.error(request, "You must provide a date and time for the interview.")
        else:
            application.status = Application.Status.INTERVIEW
            application.interview_link = interview_link if interview_link else None
            application.interview_location = interview_location if interview_location else None
            application.interview_date = interview_date
            application.interview_time = interview_time
            application.save()
            create_application_status_change_notification(application)

            messages.success(request, "Interview scheduled successfully.")
            return redirect("view_applicants")

    return render(request, "schedule_interview.html", {"application": application})



class ApplicationsView(UserIsJobseekerMixin, ListView):
    model = Application
    paginate_by = 25

    def get_ordering(self):
        return self.request.GET.get("sort", "-applied_at")

    def get_queryset(self):
        queryset = super().get_queryset().filter(jobseeker=self.request.user.jobseeker).select_related("job_posting")

        if status_filter := self.request.GET.get("status"):
            queryset = queryset.filter(status=status_filter)
        return queryset

    def get_context_data(self, **kwargs):
        return {**super().get_context_data(**kwargs), "form": FilterApplicationsForm(self.request.GET)}
