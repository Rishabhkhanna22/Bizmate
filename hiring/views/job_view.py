from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Q, Value as V
from django.db.models.functions import Concat
from django.shortcuts import render, redirect, get_object_or_404
from django.views.generic.detail import DetailView
from django.views.generic.list import ListView
from hiring.forms import SearchJobseekerForm, JobseekerProfileForm, CreateJobForm, FilterJobPostingsForm, ApplicationForm
from hiring.models import Jobseeker, Employer, JobPosting, Application, Favourite, Company
from hiring.helpers import redirect_if_user_not_employer, redirect_if_user_not_jobseeker, redirect_if_user_is_jobseeker, UserIsJobseekerMixin, UserIsNotJobseekerMixin, UserIsEmployerMixin, UserIsNotEmployerMixin

@login_required
@redirect_if_user_not_jobseeker
def add_to_favourites(request, job_id):
    job = get_object_or_404(JobPosting, id=job_id)
    job_seeker = Jobseeker.objects.get(user=request.user)
    Favourite.objects.get_or_create(job_seeker=job_seeker, job_posting=job)
    return redirect('job_detail', pk=job_id)


@login_required
@redirect_if_user_not_jobseeker
def remove_from_favourites(request, job_id):
    job = get_object_or_404(JobPosting, id=job_id)
    job_seeker = Jobseeker.objects.get(user=request.user)
    Favourite.objects.filter(job_seeker=job_seeker, job_posting=job).delete()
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
def apply_for_job(request, job_id):
    job = get_object_or_404(JobPosting, id=job_id)
    jobseeker = get_object_or_404(Jobseeker, user=request.user)

    if Application.objects.filter(jobseeker=jobseeker, job_posting=job).exists():
        messages.info(request, "You have already applied for this job.")
        return redirect('job_detail', pk=job_id)

    application = Application(jobseeker=jobseeker, job_posting=job)

    if request.method == "POST":
        application_form = ApplicationForm(request.POST, instance=application)
        profile_form = JobseekerProfileForm(request.POST, request.FILES, instance=jobseeker)
        if application_form.is_valid() and profile_form.is_valid():
            profile_form.save()
            application_form.save()
            messages.success(request, "Your application has been submitted.")
            return redirect('job_detail', pk=job_id)
    else:
        application_form = ApplicationForm(instance=application)
        profile_form = JobseekerProfileForm(instance=jobseeker)

    return render(request, 'apply_for_job.html', {
        'application_form': application_form,
        'profile_form': profile_form,
        'job': job,
    })

@login_required
@redirect_if_user_not_employer
def create_job(request):
    if request.method == 'POST':
        form = CreateJobForm(request.POST)
        if form.is_valid():
            job = form.save(commit=False)
            job.created_by = request.user
            job.save()
            form.save_m2m()
            return redirect('list_employer_jobs')
    else:
        form = CreateJobForm()
    return render(request, 'create_job.html', {'form': form})


@login_required
@redirect_if_user_is_jobseeker
def edit_job(request, job_id):
    if not JobPosting.objects.filter(id=job_id).exists():
        messages.error(request, "Job Listing does not exist")
        return redirect('dashboard')
    job = JobPosting.objects.get(id=job_id)
    if request.user.is_staff:
        messages.info(request, "You are admin. Edit Responsibily")
    elif not job.created_by == request.user:
        messages.error(request, "You are not the creator of this job listing.")
        return redirect('dashboard')
    if request.method == 'POST':
        form = CreateJobForm(request.POST, instance=job)
        if form.is_valid():
            form.save()
            return redirect('list_employer_jobs')
    else:
        form = CreateJobForm(instance=job)
    context = {'form': form, 'job_id': job_id}
    return render(request, 'edit_job.html', context)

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


class EmployerListView(ListView):
    model = Employer
    paginate_by = 25
    ordering = ["company_name__name"]

    def get_queryset(self):
        queryset = super().get_queryset()

        if self.request.user.is_authenticated and Employer.objects.filter(user=self.request.user).exists():
            user_company = self.request.user.employer.company_name
            queryset = queryset.filter(company_name=user_company)

        if query := self.request.GET.get("query"):
            queryset = queryset.filter(company_name__name__icontains=query)

        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["form"] = True

        if self.request.user.is_authenticated and Employer.objects.filter(user=self.request.user).exists():
            context["is_manager"] = self.request.user.employer.is_manager
        else:
            context["is_manager"] = False

        return context

@login_required
@redirect_if_user_not_employer
def remove_employer(request, employer_id):
    if not request.user.employer.is_manager:
        messages.error(request, "You are not authorized to remove employers.")
        return redirect("employer_list")

    if request.method == 'POST':
        employer_to_remove = get_object_or_404(Employer, id=employer_id)
    
        if employer_to_remove.company_name != request.user.employer.company_name:
            messages.error(request, "You can only remove employers from your own company.")
            return redirect("employer_list")

        if employer_to_remove.is_manager:
            messages.error(request, "You cannot remove a manager.")
            return redirect("employer_list")

        employer_to_remove.user.delete()
        messages.success(request, f"Employer {employer_to_remove.user.first_name} {employer_to_remove.user.last_name} has been removed.")
        return redirect('employer_list')

    messages.error(request, "Invalid request.")
    return redirect("employer_list")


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
    employer = get_object_or_404(Employer, user=request.user)
    applications = Application.objects.filter(
        job_posting__created_by=request.user
    ).select_related('job_posting', 'jobseeker', 'jobseeker__user')
    return render(request, 'view_applicants.html', {'applications': applications})
