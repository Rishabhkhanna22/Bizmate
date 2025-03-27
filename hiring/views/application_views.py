from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Q, F
from django.shortcuts import render, redirect, get_object_or_404
from django.views.generic.edit import FormView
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


# View for jobseeker to apply for a job
class ApplyForJobView(UserIsJobseekerMixin, FormView):
    template_name = 'apply_for_job.html'
    form_class = JobseekerProfileForm

    def dispatch(self, request, *args, **kwargs):
        # Ensure that the user is a jobseeker
        if not hasattr(request.user, "jobseeker"):
            return self.handle_no_permission()

        # Retrieve job and jobseeker
        self.job = get_object_or_404(JobPosting, id=kwargs['job_id'])
        self.jobseeker = request.user.jobseeker

        # Prevent duplicate applications
        if Application.objects.filter(jobseeker=self.jobseeker, job_posting=self.job).exists():
            messages.info(request, "You have already applied for this job.")
            return redirect('job_detail', pk=self.job.id)

        return super().dispatch(request, *args, **kwargs)

    def get_form(self, form_class=None):
        # Pass the jobseeker instance to the form
        return self.form_class(instance=self.jobseeker, **self.get_form_kwargs())

    def form_valid(self, form):
        # Save jobseeker profile and create application
        form.save()
        Application.objects.create(
            jobseeker=self.jobseeker,
            job_posting=self.job,
            applied_at=now(),
            status="AP"
        )
        messages.success(self.request, "Your application has been submitted successfully.")
        return redirect('job_detail', pk=self.job.id)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['job'] = self.job
        context['profile_form'] = context.get('form')
        return context

# View for employer to view applicants for a job
class ViewApplicantsListView(UserIsEmployerMixin, ListView):
    model = Application
    context_object_name = "applications"
    template_name = "view_applicants.html"
    paginate_by = 20

    def get_queryset(self):
        user = self.request.user
        employer = get_object_or_404(Employer, user=user)
        
        # Get applications related to employer's job postings
        job_postings = JobPosting.objects.filter(company=employer.company_name)
        applications = Application.objects.filter(
            job_posting__in=job_postings
        ).select_related('jobseeker', 'job_posting', 'jobseeker__user')

        applications = self.apply_filters(applications)
        applications = self.apply_sorting(applications)

        return applications

    # Filter applications based on query, job_id and status
    def apply_filters(self, queryset):
        query = self.request.GET.get("query", "").strip()
        job_id = self.request.GET.get("job_id")
        status = self.request.GET.get("status")

        if query:
            queryset = queryset.filter(
                Q(jobseeker__user__first_name__icontains=query) |
                Q(jobseeker__user__last_name__icontains=query) |
                Q(job_posting__title__icontains=query)
            )
        if job_id:
            queryset = queryset.filter(job_posting_id=job_id)
        if status:
            queryset = queryset.filter(status=status)
        return queryset

    # Sort applications based on sort and order
    def apply_sorting(self, queryset):
        sort_by = self.request.GET.get("sort", "date")
        order = self.request.GET.get("order", "desc")

        sort_mapping = {
            "name": "jobseeker__user__first_name",
            "job": "job_posting__title",
            "status": "status",
            "date": "applied_at"
        }

        if sort_by in sort_mapping:
            field = sort_mapping[sort_by]
            queryset = queryset.order_by(
                F(field).asc() if order == "asc" else F(field).desc()
            )
        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context.update({
            "job_postings": JobPosting.objects.filter(company=self.request.user.employer.company_name),
            "query": self.request.GET.get("query", "").strip(),
            "selected_job": self.request.GET.get("job_id"),
            "selected_status": self.request.GET.get("status"),
            "sort_by": self.request.GET.get("sort", "date"),
            "order": self.request.GET.get("order", "desc"),
        })
        return context

# View for employer to view a single application
class ApplicationDetailView(UserIsEmployerMixin, DetailView):
    model = Application
    context_object_name = "application"
    template_name = "view_application.html"

    def get_queryset(self):
        # Ensure the application belongs to one of the employer's job postings
        return super().get_queryset().filter(
            job_posting__in=self.request.user.employer.company_name.jobposting_set.all()
            )

    def get_object(self):
        # Mark the application as "Under Review" when viewed if it's new 
        application = super().get_object()
        if application.status == Application.Status.APPLIED:
            application.status = Application.Status.UNDER_REVIEW
            application.save()
            create_application_status_change_notification(application)
        return application

# Base view for accepting and rejecting applications
class EmployerInteractApplicationView(RedirectView):
    """Not intended to be used directly, but as a base view for accepting and rejecting applications"""
    application_status = Application.Status.APPLIED
    success_message = "Application has been interacted with successfully"

    @method_decorator(login_required, name="dispatch")
    @method_decorator(redirect_if_user_not_employer, name="dispatch")
    # Mark the application as accepted or rejected and create a notification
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
        # Get application only if it belongs to the employer
        self.application = get_object_or_404(
            Application,
            id=self.kwargs["application_id"],
            job_posting__in=self.request.user.employer.company_name.jobposting_set.all()
        )

# Views to accept applications
class AcceptApplicationView(EmployerInteractApplicationView):
    application_status = Application.Status.OFFERED
    success_message = "Application has been accepted."

# Views to reject applications
class RejectApplicationView(EmployerInteractApplicationView):
    application_status = Application.Status.REJECTED
    success_message = "Application has been rejected."

# View to schedule an interview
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
        # Validate input
        if not (interview_link or interview_location):
            messages.error(request, "You must enter either a video link or a location.")
        elif not interview_date or not interview_time:
            messages.error(request, "You must provide a date and time for the interview.")
        else:
            # Save the interview details and update the application status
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

# View to view applications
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
