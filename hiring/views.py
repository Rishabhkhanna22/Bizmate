from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.models import User
from django.urls import reverse
from django.views.generic.list import ListView
from django.db.models import Q

from hiring.models import JobListing, JobType, RemoteOptions
from hiring.forms import SignUpForm, CreateJobForm


def landing(request):
    return render(request, 'landing.html')


def dashboard(request):
    return render(request, 'dashboard.html')


def signup(request):
    if request.method == 'POST':
        form = SignUpForm(request.POST)
        if form.is_valid():
            user = User.objects.create_user(username=form.cleaned_data['username'], password=form.cleaned_data['password'])
            # role = form.cleaned_data['role']
            # if role == 'jobseeker':
            #     Jobseeker.objects.create(user=user, name=form.cleaned_data['name'])
            # elif role == 'employer':
            #     Employer.objects.create(user=user, name=form.cleaned_data['name'])
            login(request, user)
            # return redirect('jobs' if role == 'jobseeker' else 'adverts')
            return redirect(reverse("dashboard"))
    else:
        form = SignUpForm()
    return render(request, 'signup.html', {'form': form})


def create_job(request):
    """
    if isinstance(request.user, Jobseeker):
        return redirect('dashboard')
    """
    
    if request.method == 'POST':
        form = CreateJobForm(request.POST)
        if form.is_valid():
            try:
                job = form.save(commit=False)       #This try-except block may not be necessary as
                job.created_by = request.user       #there are no uniqueness constraints in the model
                job.save()                          #The same can be said for the edit_job view
                form.save_m2m()
            except:
                form.add_error(None, "It was not possible to create this job")
                return render(request, 'create_job.html', {'form': form})
            else:
                return redirect('list_employer_jobs')
    else:
        form = CreateJobForm()
    return render(request, 'create_job.html', {'form': form})

def edit_job(request, job_id):
    """
    if isinstance(request.user, Jobseeker):
        return redirect('dashboard')
    """

    if not JobListing.objects.filter(id=job_id).exists():
        messages.error(request, "Job Listing does not exist")
        return redirect('dashboard')

    job = JobListing.objects.get(id=job_id)

    if not job.created_by == request.user:
        messages.error(request, "You are not the creator of this job listing.")
        return redirect('dashboard')

    if request.method == 'POST':
        form = CreateJobForm(request.POST, instance=job)
        if form.is_valid():
            try:
                form.save()
            except:
                form.add_error(None, "It was not possible to edit this job")
                return render(request, 'edit_job.html', {'form': form})
            else:
                return redirect(reverse('list_employer_jobs'))
    else:
        form = CreateJobForm(instance=job)
    context = {
        'form': form,
        'job_id': job_id
    }
    return render(request, 'edit_job.html', context)

def list_employer_jobs(request):
    return redirect('dashboard')

class JobListingsView(ListView):
    """Show job listings to job seekers."""

    model = JobListing
    template_name = "job_listings.html"
    paginate_by = 25
    sort_options = (
        ("-created_at", "Newest First"),
        ("created_at", "Oldest First"),
        ("-salary", "Salary (High to Low)"),
        ("salary", "Salary (Low to High)"),
    )

    def get_ordering(self):
        return self.request.GET.get("sort", "-created_at")

    def get_queryset(self):
        queryset = super().get_queryset()

        # Title and description
        query = self.request.GET.get("query")
        if query is not None:
            queryset = queryset.filter(Q(title__icontains=query) | Q(description__icontains=query))
        # Location
        location = self.request.GET.get("location")
        if location is not None:
            queryset = queryset.filter(location__icontains=location)
        # Job Types
        job_types = self.request.GET.getlist("job_types")
        if job_types:
            queryset = queryset.filter(job_types__name__in=job_types)
        # Remote Options
        remote_options = self.request.GET.getlist("remote_options")
        if remote_options:
            queryset = queryset.filter(remote_options__choice__in=remote_options)
        # Min/Max Salary
        min_salary, max_salary = self.request.GET.get("min_salary"), self.request.GET.get("max_salary")
        if min_salary:
            queryset = queryset.filter(salary__gte=int(min_salary))
        if max_salary:
            queryset = queryset.filter(salary__lte=int(max_salary))

        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data()
        context["filters"] = {
            "job_types": JobType.Types.choices,
            "selected_job_types": self.request.GET.getlist("job_types"),
            "remote_options": tuple(RemoteOptions.remote_choices.items()),
            "selected_remote_options": self.request.GET.getlist("remote_options"),
            "sort_options": self.sort_options,
        }
        return context
