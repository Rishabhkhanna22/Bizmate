from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required
from django.http import FileResponse, HttpResponse
from django.urls import reverse
from django.views.generic.list import ListView
from django.db.models import Q

from hiring.forms import (
    EmployerSignUpForm, JobseekerSignUpForm,
    SearchJobseekerForm, JobseekerProfileForm,
    EmployerProfileForm, UserSignUpForm,
    CreateJobForm,
)
from hiring.models import (
    Jobseeker, Employer,
    JobPosting, Application, Favourite,
    JobType, RemoteOptions,
    Notification,
)


def landing(request):
    return render(request, 'landing.html')

def account_type(request):
    return render(request, 'account_type.html')

# View for employer signup page
def employer_signup(request):
    return _signup(request, EmployerSignUpForm, 'employer_signup.html')

# View for jobseeker signup page
def jobseeker_signup(request):
    return _signup(request, JobseekerSignUpForm, 'jobseeker_signup.html')

# View for the dashboard page
@login_required
def dashboard(request):
    jobseeker = getattr(request.user, 'jobseeker', None) if request.user.is_authenticated else None
    applications = Application.objects.filter(jobseeker=jobseeker).select_related('job_posting') if jobseeker else []

    status_filter = request.GET.get('status', None)
    sort_order = request.GET.get('sort', 'newest')
    applications = applications.filter(status=status_filter) if status_filter else applications
    applications = applications.order_by('-applied_at') if sort_order == 'newest' else applications.order_by('applied_at')
    return render(request, 'dashboard.html', {'applications': applications})

@login_required
def send_invite(request, jobseeker_id):
    if request.method != "POST":
        return redirect('search_jobseeker')

    employer = Employer.objects.get(user=request.user)

    jobseeker = get_object_or_404(Jobseeker, id=jobseeker_id)

    notification_message = f"{employer.company_name} invites you to apply for a position."
    Notification.objects.create(
        recipient=jobseeker.user,
        type=notification_message
    )

    messages.success(request, "Invitation sent!")
    return redirect('search_jobseeker')

# View for account management
def edit_profile(request):
    profile = None
    form = None 
    if Jobseeker.objects.filter(user=request.user).exists():
        profile = Jobseeker.objects.get(user=request.user)
        form = JobseekerProfileForm(request.POST or None, 
                                    request.FILES or None, 
                                    instance=profile)
    elif Employer.objects.filter(user=request.user).exists():
        profile = Employer.objects.get(user=request.user)
        form = EmployerProfileForm(request.POST or None,
                                   request.FILES or None, 
                                   instance=profile)
        
    if profile is None:
        return redirect('dashboard')
    
    if request.method == 'POST':
        if form.is_valid():
            form.save()
            return redirect('dashboard')  
        else:
            print("Form Errors:", form.errors)

    return render(request, 'edit_profile.html', {'form': form})

def notifications(request):
    user = request.user
    read_notifications = Notification.objects.filter(recipient=user, is_read=True).order_by('created_at')
    unread_notifications = Notification.objects.filter(recipient=user, is_read=False).order_by('created_at')

    return render(request, 'notifications.html', {'read_notifications': read_notifications,'unread_notifications': unread_notifications})

def change_notification_to_read(request, notification_id):
    if request.method == 'POST':
        notification = get_object_or_404(Notification, id=notification_id)
        notification.is_read = True
        notification.save()
    return redirect('notifications')

@login_required
def search_jobseeker(request):
    if not Employer.objects.filter(user=request.user).exists():
        return redirect('dashboard')

    form = SearchJobseekerForm(request.GET)
    jobseekers = form.filter_jobseekers()

    return render(request, 'search_jobseeker.html', {'form': form, 'jobseekers': jobseekers})

@login_required
def jobseeker_details(request, jobseeker_id):
    jobseeker = get_object_or_404(Jobseeker, id=jobseeker_id)
    return render(request, 'jobseeker_details.html', {'jobseeker': jobseeker})

@login_required
# View for downloading CV
def download_cv(request):
    jobseeker = get_object_or_404(Jobseeker, user=request.user)
     
    if not jobseeker.cv_file.name:
        return HttpResponse("No CV uploaded", status=404)

    return FileResponse(jobseeker.cv_file.open(), as_attachment=True)

# Helper function to validate form data
def _validate_form(request, form):
    if form.is_valid():
        user_type = form.save()
        login(request, user_type.user)
        return redirect('dashboard')

# Helper function to handle user signup
def _signup(request, form_class, template_name):
    if request.method == 'POST':
        form = form_class(request.POST)
        response =  _validate_form(request, form)
        if response: return response
    form = form_class()
    return render(request, template_name, {'form': form})
  
@login_required
def add_to_favourites(request, job_id):
    job = get_object_or_404(JobPosting, id=job_id)
    job_seeker = request.user.jobseeker
    Favourite.objects.get_or_create(job_seeker=job_seeker, job_posting=job)
    return redirect('job_detail', job_id=job_id)

@login_required
def remove_from_favourites(request, job_id):
    job = get_object_or_404(JobPosting, id=job_id)
    job_seeker = request.user.jobseeker
    Favourite.objects.filter(job_seeker=job_seeker, job_posting=job).delete()
    return redirect('job_detail', job_id=job_id)

@login_required
def view_favourites(request):
    job_seeker = request.user.jobseeker
    favourites = Favourite.objects.filter(job_seeker=job_seeker)
    return render(request, 'favourites.html', {'favourites': favourites})

@login_required
def apply_for_job(request, job_id):
    job = get_object_or_404(JobPosting, id=job_id)
    job_seeker = request.user.jobseeker
    Application.objects.get_or_create(job_seeker=job_seeker, job_posting=job)
    return redirect('job_detail', job_id=job_id)

@login_required
def job_detail(request, job_id):
    job = get_object_or_404(JobPosting, id=job_id)
    return render(request, 'job_detail.html', {'job': job})

@login_required
def create_job(request):
    if not Employer.objects.filter(user=request.user).exists():
        return redirect('dashboard')
    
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
def edit_job(request, job_id):
    if not Employer.objects.filter(user=request.user).exists():
        return redirect('dashboard')
    
    if not JobPosting.objects.filter(id=job_id).exists():
        messages.error(request, "Job Listing does not exist")
        return redirect('dashboard')

    job = JobPosting.objects.get(id=job_id)

    if not job.created_by == request.user:
        messages.error(request, "You are not the creator of this job listing.")
        return redirect('dashboard')

    if request.method == 'POST':
        form = CreateJobForm(request.POST, instance=job)
        if form.is_valid():
            form.save()
            return redirect(reverse('list_employer_jobs'))
    else:
        form = CreateJobForm(instance=job)
    context = {
        'form': form,
        'job_id': job_id
    }
    return render(request, 'edit_job.html', context)

@login_required
def list_employer_jobs(request):
    if not Employer.objects.filter(user=request.user).exists():
        return redirect('dashboard')
    
    job_postings = JobPosting.objects.filter(created_by=request.user)
    context = {
        'job_postings': job_postings
    }

    return render(request, 'list_employer_jobs.html', context)

class JobListingsView(ListView):
    """Show job listings to job seekers."""

    model = JobPosting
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
            "remote_options": RemoteOptions.REMOTE_CHOICES,
            "selected_remote_options": self.request.GET.getlist("remote_options"),
            "sort_options": self.sort_options,
        }
        return context

@login_required
def job_applicants(request, job_id):  
    job = get_object_or_404(Job, id=job_id, created_by=request.user)  
    applications = job.applications.all()
    return render(request, 'applicants.html', {'job': job, 'applications': applications})

@login_required
def save_jobseeker(request, jobseeker_id):
    employer = get_object_or_404(Employer, user=request.user)  # Get the employer profile
    jobseeker = get_object_or_404(Jobseeker, id=jobseeker_id)
    
    employer.saved_jobseekers.add(jobseeker)  # Add jobseeker to saved list
    return redirect("saved_jobseekers")

@login_required
def unsave_jobseeker(request, jobseeker_id):
    employer = get_object_or_404(Employer, user=request.user)
    jobseeker = get_object_or_404(Jobseeker, id=jobseeker_id)
    
    employer.saved_jobseekers.remove(jobseeker)  # Remove jobseeker from saved list
    return redirect("saved_jobseekers")

@login_required
def saved_jobseekers(request):
    employer = get_object_or_404(Employer, user=request.user)
    saved = employer.saved_jobseekers.all()  # Get all saved jobseekers
    
    return render(request, "saved_jobseekers.html", {"saved_jobseekers": saved})
