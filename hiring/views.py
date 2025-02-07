from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login
from django.contrib.auth.models import User
from .models import Jobseeker, Employer, Notification, Job, JobTypes
from .forms import EmployerSignUpForm, JobseekerSignUpForm, SearchJobseekerForm, JobseekerProfileForm, EmployerProfileForm, UserSignUpForm
from .models import Jobseeker, Employer, Application, JobPosting, Favourite
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import FileResponse, HttpResponse
from django.urls import reverse
from django.views.generic.list import ListView
from django.db.models import Q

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
    applications = Application.objects.filter(jobseeker=jobseeker) if jobseeker else []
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
    if Jobseeker.objects.filter(user=request.user).exists():
        profile = Jobseeker.objects.get(user=request.user)
        form = JobseekerProfileForm(instance=profile)
    elif Employer.objects.filter(user=request.user).exists():
        profile = Employer.objects.get(user=request.user)
        form = EmployerProfileForm(instance=profile)
    else:
        form.save()
        return redirect('dashboard') 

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
