from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login
from django.contrib.auth.models import User
from django.urls import reverse
from django.views.generic.list import ListView
from django.db.models import Q

from hiring.models import Job, JobTypes, Jobseeker, SavedJobseeker
from hiring.forms import SignUpForm
from django.contrib.auth.decorators import login_required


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


class JobsView(ListView):
    """Show job listings to job seekers."""

    model = Job
    template_name = "job_listings.html"
    paginate_by = 25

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

        # Job Type
        job_type = self.request.GET.get("job_type")
        if job_type:
            queryset = queryset.filter(job_types__name=job_type)

        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data()
        context["job_types"] = JobTypes.Types.choices
        context["sort_options"] = (("-created_at", "Newest First"), ("created_at", "Oldest First"), ("-salary", "Salary (High to Low)"), ("salary", "Salary (Low to High)"))
        return context

@login_required
def job_applicants(request, job_id):  
    job = get_object_or_404(Job, id=job_id, created_by=request.user)  
    applications = job.applications.all()  
    return render(request, 'job_applicants.html', {'job': job, 'applications': applications})

@login_required
def save_jobseeker(request, jobseeker_id):
    jobseeker = get_object_or_404(Jobseeker, id=jobseeker_id)
    SavedJobseeker.objects.get_or_create(employer=request.user, jobseeker=jobseeker)
    return redirect("search_jobseekers")

@login_required
def unsave_jobseeker(request, jobseeker_id):
    jobseeker = get_object_or_404(Jobseeker, id=jobseeker_id)
    SavedJobseeker.objects.filter(employer=request.user, jobseeker=jobseeker).delete()
    return redirect("search_jobseekers")

@login_required
def saved_jobseekers(request):
    saved = SavedJobseeker.objects.filter(employer=request.user).select_related("jobseeker")
    return render(request, "saved_jobseekers.html", {"saved_jobseekers": saved})
