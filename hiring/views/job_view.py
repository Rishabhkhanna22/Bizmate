from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Q, F, Value as V
from django.db.models.functions import Concat
from django.shortcuts import render, redirect, get_object_or_404
from django.urls import reverse, reverse_lazy
from django.views.generic.detail import DetailView
from django.utils.timezone import now
from django.views.generic.list import ListView
from django.views.generic.edit import CreateView, UpdateView, DeleteView
from hiring.forms import SearchJobseekerForm, JobseekerProfileForm, CreateJobForm, FilterJobPostingsForm, ApplicationForm
from hiring.models import Jobseeker, Employer, JobPosting, Application, Favourite, Company
from hiring.helpers import (
    redirect_if_user_not_employer, redirect_if_user_not_jobseeker, redirect_if_user_is_jobseeker,
    UserIsJobseekerMixin, UserIsNotJobseekerMixin, UserIsEmployerMixin, UserIsNotEmployerMixin, UserRoleMixin
)


@login_required
@redirect_if_user_not_jobseeker
def add_to_favourites(request, job_id):
    job = get_object_or_404(JobPosting, id=job_id)
    Favourite.objects.get_or_create(job_seeker=request.user.jobseeker, job_posting=job)
    messages.success(request, f"{job} added to favourites!")
    return redirect('job_detail', pk=job_id)


@login_required
@redirect_if_user_not_jobseeker
def remove_from_favourites(request, job_id):
    job = get_object_or_404(JobPosting, id=job_id)
    Favourite.objects.filter(job_seeker=request.user.jobseeker, job_posting=job).delete()
    messages.error(request, f"{job} removed from favourites.")
    return redirect('job_detail', pk=job_id)


class FavouriteJobPostingListView(UserIsJobseekerMixin, ListView):
    model = JobPosting
    paginate_by = 25
    ordering = ["-favourite__saved_on"]

    def get_queryset(self):
        return super().get_queryset().filter(favourite__job_seeker=self.request.user.jobseeker)

    def get_context_data(self, **kwargs):
        return {**super().get_context_data(), "title": "Favourites"}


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

class JobCreateView(UserIsEmployerMixin, CreateView):
    model = JobPosting
    form_class = CreateJobForm
    success_url = reverse_lazy('list_employer_jobs')

    def form_valid(self, form):
        self.object = form.save(commit=False)
        self.object.created_by = self.request.user
        self.object.save()
        return redirect(self.get_success_url())

class JobUpdateView(UserIsNotJobseekerMixin, UpdateView):
    model = JobPosting
    form_class = CreateJobForm
    success_url = reverse_lazy('list_employer_jobs')
    template_name_suffix = '_update_form'

    def get_queryset(self):
        queryset = super().get_queryset()
        if self.request.user.is_staff:
            return queryset
        else:
            return queryset.filter(created_by=self.request.user)

class JobDeleteView(UserIsNotJobseekerMixin, DeleteView):
    model = JobPosting
    success_url = reverse_lazy('list_employer_jobs')
    context_object_name = 'job'
    #May need to add separate redirect urls for admin and employer as employer_list_jobs only
    #works for employers, not admin

    def get_queryset(self):
        queryset = super().get_queryset()
        if self.request.user.is_staff:
            return queryset
        else:
            return queryset.filter(created_by=self.request.user)


class SearchJobseekerView(UserIsNotJobseekerMixin, ListView):
    model = Jobseeker
    context_object_name = "jobseekers"
    paginate_by = 25

    def get_ordering(self):
        if self.request.GET.get("sort_by") == "name":
            return ("user__first_name", "user__last_name")
        else:
            return ("-availability",)

    def get_queryset(self):
        queryset = super().get_queryset()
        if query := self.request.GET.get("query", "").strip():
            queryset = queryset.annotate(full_name=Concat('user__first_name', V(' '), 'user__last_name')).filter(
                Q(full_name__icontains=query) |
                Q(user__username__icontains=query)
            )
        if skills := self.request.GET.get('skills'):
            skill_list = [skill.strip().lower() for skill in skills.split(",")]
            for skill in skill_list:
                queryset = queryset.filter(skills__icontains=skill)
        if experience := self.request.GET.get('experience'):
            experience_list = [exper.strip().lower() for exper in experience.split(",")]
            for experience in experience_list:
                queryset = queryset.filter(experience__icontains=experience)
        filters = {k: v for k, v in self.request.GET.items() if v and k not in ["query", "sort_by", "skills", "experience", "page"]}
        queryset = queryset.filter(**filters)

        if not self.request.user.is_staff:
            queryset = queryset.filter(user__is_active=True)

        return queryset.distinct()

    def get_context_data(self, **kwargs):
        context = super().get_context_data()
        context["form"] = SearchJobseekerForm(self.request.GET)
        context["is_admin"] = self.request.user.is_staff
        return context


class JobPostingListView(ListView):
    model = JobPosting
    paginate_by = 25

    def get_ordering(self):
        return self.request.GET.get("sort", "-created_at")

    def get_queryset(self):
        queryset = super().get_queryset()

        # Title and description
        if query := self.request.GET.get("query"):
            queryset = queryset.filter(Q(title__icontains=query) | Q(description__icontains=query))
        # Filters
        if (form := FilterJobPostingsForm(self.request.GET)).is_valid():
            queryset = queryset.filter(**form.cleaned_data)
        else:
            return self.model.objects.none()
        # Employer (only available from employer detail page)
        if created_by_id := self.request.GET.get("created_by_id"):
            queryset = queryset.filter(created_by_id=created_by_id)

        return queryset.distinct()

    def get_context_data(self, **kwargs):
        context = super().get_context_data()
        context["form"] = FilterJobPostingsForm(self.request.GET)
        if created_by_id := self.request.GET.get("created_by_id"):
            company_name = get_object_or_404(Company, employer__user_id=created_by_id).name
            context["title"] = f"{company_name}'s Job Postings"
        return context


class EmployerJobPostingListView(UserIsEmployerMixin, JobPostingListView):
    def get_queryset(self):
        return super().get_queryset().filter(created_by=self.request.user)

    def get_context_data(self, **kwargs):
        context = super().get_context_data()
        context["is_employer"] = True
        context["title"] = "My Job Postings"
        return context


class JobPostingDetailView(UserIsNotEmployerMixin, DetailView):
    model = JobPosting


class EmployerListView(UserIsNotEmployerMixin, ListView):
    model = Employer
    paginate_by = 25
    ordering = ["company_name__name"]

    def get_queryset(self):
        if query := self.request.GET.get("query"):
            return super().get_queryset().filter(company_name__name__icontains=query)
        return super().get_queryset()

    def get_context_data(self):
        return {**super().get_context_data(), "form": True}


class EmployerDetailView(UserIsNotEmployerMixin, DetailView):
    model = Employer


class JobseekerDetailView(UserIsNotJobseekerMixin, DetailView):
    model = Jobseeker


@login_required
@redirect_if_user_not_employer
def job_applicants(request, job_id):
    job = get_object_or_404(JobPosting, id=job_id, created_by=request.user)
    applications = job.application_set.all()
    return render(request, 'applicants.html', {'job': job, 'applications': applications})


@login_required
@redirect_if_user_not_employer
def save_jobseeker(request, jobseeker_id):
    employer = get_object_or_404(Employer, user=request.user)
    jobseeker = get_object_or_404(Jobseeker, id=jobseeker_id)
    employer.saved_jobseekers.add(jobseeker)
    return redirect("saved_jobseekers")


@login_required
@redirect_if_user_not_employer
def unsave_jobseeker(request, jobseeker_id):
    employer = get_object_or_404(Employer, user=request.user)
    jobseeker = get_object_or_404(Jobseeker, id=jobseeker_id)
    employer.saved_jobseekers.remove(jobseeker)
    return redirect("saved_jobseekers")


@login_required
@redirect_if_user_not_employer
def saved_jobseekers(request):
    employer = get_object_or_404(Employer, user=request.user)
    saved = employer.saved_jobseekers.all()
    return render(request, "saved_jobseekers.html", {"saved_jobseekers": saved})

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

@login_required
@redirect_if_user_not_employer
def view_application(request, application_id):
    """View a job application, update status to 'Under Review', and provide options to reject or schedule an interview."""

    application = get_object_or_404(Application, id=application_id)

    if application.status == Application.Status.APPLIED:
        application.status = Application.Status.UNDER_REVIEW
        application.save()

    return render(request, "view_application.html", {"application": application})

@login_required
@redirect_if_user_not_employer
def reject_application(request, application_id):
    """Reject an application by updating its status to 'Rejected'."""
    application = get_object_or_404(Application, id=application_id)

    application.status = Application.Status.REJECTED
    application.save()

    messages.success(request, "Application has been rejected.")
    return redirect("view_applicants")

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

            messages.success(request, "Interview scheduled successfully.")
            return redirect("view_applicants")

    return render(request, "schedule_interview.html", {"application": application})

@login_required
@redirect_if_user_not_employer
def accept_application(request, application_id):
    """Accept an application by updating its status to 'Accepted'."""
    application = get_object_or_404(Application, id=application_id)

    application.status = Application.Status.OFFERED
    application.save()

    messages.success(request, "Application has been accepted.")
    return redirect("view_applicants")
