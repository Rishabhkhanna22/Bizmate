from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.db.models import Q, F
from django.shortcuts import render, redirect, get_object_or_404
from django.urls import reverse, reverse_lazy
from django.views.generic.base import View
from django.views.generic.detail import DetailView
from django.views.generic.edit import CreateView, UpdateView, DeleteView
from django.views.generic.list import ListView
from django.utils.timezone import now

from hiring.forms import JobseekerProfileForm, CreateJobForm, FilterJobPostingsForm, FilterApplicationsForm
from hiring.models import Jobseeker, Employer, JobPosting, Application, Favourite, Company
from hiring.helpers import (
    redirect_if_user_not_employer, redirect_if_user_not_jobseeker,
    UserIsAuthenticatedMixin, UserIsJobseekerMixin, UserIsNotJobseekerMixin, UserIsEmployerMixin, UserIsNotEmployerMixin,
)

"""View to add a job to the users favourite jobs"""
class AddToFavouriteView(UserIsJobseekerMixin, View):
    def post(self, request, job_id):
        job = get_object_or_404(JobPosting, id=job_id)
        Favourite.objects.get_or_create(job_seeker=request.user.jobseeker, job_posting=job)
        messages.success(request, f"{job} added to favourites!")
        return redirect('job_detail', pk=job_id)

"""View to remove a job from the users favourite jobs"""
class RemoveFromFavouriteView(UserIsJobseekerMixin, View):
    def post(self, request, job_id):
        job = get_object_or_404(JobPosting, id=job_id)
        Favourite.objects.filter(job_seeker=request.user.jobseeker, job_posting=job).delete()
        messages.error(request, f"{job} removed from favourites.")
        return redirect('job_detail', pk=job_id)

"""View to list all the favourite jobs"""
class FavouriteJobPostingListView(UserIsJobseekerMixin, ListView):
    model = JobPosting
    paginate_by = 25
    ordering = ["-favourite__saved_on"]

    def get_queryset(self):
        return super().get_queryset().filter(favourite__job_seeker=self.request.user.jobseeker)

    def get_context_data(self, **kwargs):
        return {**super().get_context_data(**kwargs), "title": "Favourites"}

"""View for employer to create a job posting"""
class JobCreateView(UserIsEmployerMixin, CreateView):
    model = JobPosting
    form_class = CreateJobForm
    success_url = reverse_lazy("list_employer_jobs")

    def form_valid(self, form):
        self.object = form.save(commit=False)
        self.object.created_by = self.request.user
        self.object.company = self.request.user.employer.company_name
        self.object.save()
        form.save_m2m()
        return redirect(self.get_success_url())

"""View for user with employer or staff status to update a job posting"""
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
            return queryset.filter(company=self.request.user.employer.company_name)

"""View for user with employer or staff status to delete a job posting"""
class JobDeleteView(UserIsNotJobseekerMixin, DeleteView):
    model = JobPosting
    success_url = reverse_lazy('list_employer_jobs')
    context_object_name = 'job'

    def get_queryset(self):
        queryset = super().get_queryset()
        if self.request.user.is_staff:
            return queryset
        else:
            return queryset.filter(company=self.request.user.employer.company_name)

"""View for public job posting list view with filtering, sorting, and searching"""
class JobPostingListView(ListView):
    model = JobPosting
    paginate_by = 25

    def get_ordering(self):
        return self.request.GET.get("sort", "-created_at")

    def get_queryset(self):
        queryset = super().get_queryset()

        # Title, description and company name
        if query := self.request.GET.get("query"):
            queryset = queryset.filter(
                Q(title__icontains=query) | Q(description__icontains=query) | Q(company__name__icontains=query)
            )
        # Filters
        if (form := FilterJobPostingsForm(self.request.GET)).is_valid():
            queryset = queryset.filter(**form.cleaned_data)
        else:
            return self.model.objects.none()

        return queryset.distinct()

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["form"] = FilterJobPostingsForm(self.request.GET)

        # Show more verbose page titles for company or employer's job postings
        if company_id := self.request.GET.get("company_id"):
            company_name = get_object_or_404(Company, id=company_id).name
            context["title"] = f"{company_name}'s Job Postings"
        if created_by_id := self.request.GET.get("created_by_id"):
            employer_user = get_object_or_404(User, id=created_by_id)
            context["title"] = f"{employer_user.first_name} {employer_user.last_name}'s Job Postings"

        return context

"""View for listing only the employer’s job postings"""
class EmployerJobPostingListView(UserIsEmployerMixin, JobPostingListView):
    def get_queryset(self):
        return super().get_queryset().filter(company=self.request.user.employer.company_name)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["is_employer"] = True
        context["title"] = "My Job Postings"
        return context

"""View to show details of a single job posting"""
class JobPostingDetailView(DetailView):
    model = JobPosting
