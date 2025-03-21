from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.http import FileResponse, HttpResponse
from django.urls import reverse
from django.views.generic.list import ListView
from django.views.generic.detail import DetailView
from django.db.models import Q, Value as V, Count, Sum, Max
from django.contrib.auth.mixins import LoginRequiredMixin
from django.utils.decorators import method_decorator
from django.db.models.functions import Concat
from django.core.mail import send_mail
from django.conf import settings
from django.utils import timezone
from datetime import datetime

import uuid
import fitz
import openai
import os

from hiring.forms import (
    EmployerSignUpForm, JobseekerSignUpForm,
    SearchJobseekerForm, JobseekerProfileForm,
    EmployerProfileForm, UserSignUpForm,
    CreateJobForm, FilterJobPostingsForm,
)
from hiring.models import (
    Jobseeker, Employer,
    JobPosting, Application, Favourite,
    Sector, Availability, Location, Education,
    Notification, Interview, InterviewSlot, Leaderboard
)

from .recommendation import job_recommendation
from .recommendation.employer_recommendation import recommend_employers



""" Custom Decorators """
def redirect_if_user_logged_in(func):
    def decorator(request, *args, **kwargs):
        if request.user.is_authenticated:
            return redirect('dashboard')
        else:
            return func(request, *args, **kwargs)
    return decorator

def redirect_if_user_not_employer(func):
    def decorator(request, *args, **kwargs):
        if not Employer.objects.filter(user=request.user).exists():
            return redirect('dashboard')
        else:
            return func(request, *args, **kwargs)
    return decorator

def redirect_if_user_not_jobseeker(func):
    def decorator(request, *args, **kwargs):
        if not Jobseeker.objects.filter(user=request.user).exists():
            return redirect('dashboard')
        else:
            return func(request, *args, **kwargs)
    return decorator

def redirect_if_user_not_admin(func):
    def decorator(request, *args, **kwargs):
        if not request.user.is_staff:
            return redirect('dashboard')
        else:
            return func(request, *args, **kwargs)
    return decorator


@redirect_if_user_logged_in
def landing(request):
    return render(request, 'landing.html')

@redirect_if_user_logged_in
def account_type(request):
    return render(request, 'account_type.html')

# View for employer signup page
@redirect_if_user_logged_in
def employer_signup(request):
    return _signup(request, EmployerSignUpForm, 'employer_signup.html')

# View for jobseeker signup page
@redirect_if_user_logged_in
def jobseeker_signup(request):
    return _signup(request, JobseekerSignUpForm, 'jobseeker_signup.html')

# View for the dashboard page
@login_required
def dashboard(request):
    jobseeker = getattr(request.user, 'jobseeker', None)
    applications = Application.objects.filter(jobseeker=jobseeker).select_related('job_posting') if jobseeker else Application.objects.none()

    status_filter = request.GET.get('status', None)
    sort_order = request.GET.get('sort', 'newest')
    applications = applications.filter(status=status_filter) if status_filter else applications
    applications = applications.order_by('-applied_at') if sort_order == 'newest' else applications.order_by('applied_at')
    return render(request, 'dashboard.html', {'applications': applications})

@login_required
@redirect_if_user_not_employer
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
@login_required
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
            if 'cv_file' in request.FILES:
                parse_cv(profile)
            return redirect('dashboard')
    return render(request, 'edit_profile.html', {'form': form})

def parse_cv(jobseeker):
    # Extracts data from a jobseeker's CV
    if jobseeker.cv_file:
        try:
            doc = fitz.open(jobseeker.cv_file.path)
            extracted_text = "\n".join([page.get_text() for page in doc])
            jobseeker.parsed_cv_data = extracted_text
            jobseeker.save()
            print(f"Parsed CV for {jobseeker.user.username}")
        except Exception as e:
            print(f"Error parsing CV: {e}")

@login_required
def notifications(request):
    user = request.user
    read_notifications = Notification.objects.filter(recipient=user, is_read=True).order_by('created_at')
    unread_notifications = Notification.objects.filter(recipient=user, is_read=False).order_by('created_at')

    return render(request, 'notifications.html', {'read_notifications': read_notifications,'unread_notifications': unread_notifications})

@login_required
def change_notification_to_read(request, notification_id):
    if request.method == 'POST':
        notification = get_object_or_404(Notification, id=notification_id)
        notification.is_read = True
        notification.save()
    return redirect('notifications')

@login_required
@redirect_if_user_not_jobseeker
# View for downloading CV
def download_cv(request):
    jobseeker = get_object_or_404(Jobseeker, user=request.user)

    if not jobseeker.cv_file or not jobseeker.cv_file.name:
        return HttpResponse("No CV uploaded", status=404)

    return FileResponse(jobseeker.cv_file.open(), as_attachment=True)

@login_required
def send_verification_email(user):
    user = request.user

    if not user.is_verified:
        verification_link = f"http://127.0.0.1:8000/verify/{user.verification_token}/"
        send_mail(
            "Verify Your Email (Optional)",
            f"Click the link to verify your email: {verification_link}",
            settings.EMAIL_HOST_USER,
            [user.email],
        )
        messages.success(request, "Verification email sent!")
    else:
        messages.info(request, "Your email is already verified!")

    return redirect('your_template_view')


# Helper function to validate form data
def _validate_form(request, form):
    if form.is_valid():
        user_type = form.save()
        send_verification_email(user_type.user)
        login(request, user_type.user)
        return redirect('dashboard')

def verify_email(request, token):
    """Verify the user's email """
    user = get_object_or_404(User, verification_token=token)
    user.is_verified = True
    user.verification_token = None  # Remove token after verification
    user.save()
    return HttpResponse(" You are now verified! :D ")

# Helper function to handle user signup
def _signup(request, form_class, template_name):
    if request.method == 'POST':
        form = form_class(request.POST)
        response =  _validate_form(request, form)
        if response: return response
    form = form_class()
    return render(request, template_name, {'form': form})

@login_required
@redirect_if_user_not_jobseeker
def add_to_favourites(request, job_id):
    job = get_object_or_404(JobPosting, id=job_id)
    job_seeker = Jobseeker.objects.get(user=request.user)
    Favourite.objects.get_or_create(job_seeker=job_seeker, job_posting=job)
    return redirect('job_detail', job_id=job_id)

@login_required
@redirect_if_user_not_jobseeker
def remove_from_favourites(request, job_id):
    job = get_object_or_404(JobPosting, id=job_id)
    job_seeker = Jobseeker.objects.get(user=request.user)
    Favourite.objects.filter(job_seeker=job_seeker, job_posting=job).delete()
    return redirect('job_detail', job_id=job_id)

@login_required
@redirect_if_user_not_jobseeker
def view_favourites(request):
    job_seeker = Jobseeker.objects.get(user=request.user)
    favourites = Favourite.objects.filter(job_seeker=job_seeker)
    return render(request, 'favourites.html', {'favourites': favourites})

@login_required
@redirect_if_user_not_jobseeker
def apply_for_job(request, job_id):
    job = get_object_or_404(JobPosting, id=job_id)
    job_seeker = Jobseeker.objects.get(user=request.user)
    Application.objects.get_or_create(jobseeker=job_seeker, job_posting=job)
    return redirect('job_detail', job_id=job_id)

@login_required
def job_detail(request, job_id):
    job = get_object_or_404(JobPosting, id=job_id)
    return render(request, 'job_detail.html', {'job': job})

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
@redirect_if_user_not_employer
def edit_job(request, job_id):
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
            return redirect('list_employer_jobs')
    else:
        form = CreateJobForm(instance=job)
    context = {
        'form': form,
        'job_id': job_id
    }
    return render(request, 'edit_job.html', context)

@login_required
@redirect_if_user_not_employer
def list_employer_jobs(request):
    job_postings = JobPosting.objects.filter(created_by=request.user)
    context = {
        'job_postings': job_postings
    }

    return render(request, 'list_employer_jobs.html', context)


#@method_decorator(redirect_if_user_not_employer, name='dispatch')
class SearchJobseekerView(LoginRequiredMixin, ListView):
    """Show jobseekers to employers"""

    model = Jobseeker
    context_object_name = "jobseekers"
    template_name = "search_jobseeker.html"
    paginate_by = 25

    def get_ordering(self):
        if self.request.GET.get("sort_by") == "name":
            return ("user__first_name", "user__last_name")
        else:
            return("-availability")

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

        return queryset.distinct()

    def get_context_data(self, **kwargs):
        context = super().get_context_data()
        context["form"] = SearchJobseekerForm(self.request.GET)
        context["is_admin"] = self.request.user.is_staff
        return context

class JobPostingsView(ListView):
    """Show job postings to job seekers."""

    model = JobPosting
    template_name = "job_postings.html"
    paginate_by = 25

    def get_ordering(self):
        return self.request.GET.get("sort", "-created_at")

    def get_queryset(self):
        queryset = super().get_queryset()

        # Title and description
        if query := self.request.GET.get("query"):
            queryset = queryset.filter(Q(title__icontains=query) | Q(description__icontains=query))
        # Filters
        form = FilterJobPostingsForm(self.request.GET)
        if form.is_valid():
            queryset = queryset.filter(**form.cleaned_data)
        # Filter by employer (only available from link on employer detail page)
        if created_by_id := self.request.GET.get("created_by_id"):
            queryset = queryset.filter(created_by_id=created_by_id)

        return queryset.distinct()

    def get_context_data(self, **kwargs):
        context = super().get_context_data()
        context["filter_form"] = FilterJobPostingsForm(self.request.GET)
        return context


class EmployerListView(LoginRequiredMixin, ListView):
    """Show list of employers to job seekers and allows searching."""

    model = Employer
    template_name = "employer_list.html"
    paginate_by = 25
    ordering = ["company_name"]

    def get_queryset(self):
        if company_name := self.request.GET.get("company_name"):
            return super().get_queryset().filter(company_name__icontains=company_name)
        return super().get_queryset()


class EmployerDetailView(LoginRequiredMixin, DetailView):
    model = Employer
    template_name = "employer_detail.html"

class JobseekerDetailView(LoginRequiredMixin, DetailView):
    model = Jobseeker
    template_name = "jobseeker_details.html"


@login_required
@redirect_if_user_not_employer
def job_applicants(request, job_id):
    job = get_object_or_404(JobPosting, id=job_id, created_by=request.user)
    applications = job.application_set.all()
    return render(request, 'applicants.html', {'job': job, 'applications': applications})

@login_required
@redirect_if_user_not_employer
def save_jobseeker(request, jobseeker_id):
    employer = get_object_or_404(Employer, user=request.user)  # Get the employer profile
    jobseeker = get_object_or_404(Jobseeker, id=jobseeker_id)

    employer.saved_jobseekers.add(jobseeker)  # Add jobseeker to saved list
    return redirect("saved_jobseekers")

@login_required
@redirect_if_user_not_employer
def unsave_jobseeker(request, jobseeker_id):
    employer = get_object_or_404(Employer, user=request.user)
    jobseeker = get_object_or_404(Jobseeker, id=jobseeker_id)

    employer.saved_jobseekers.remove(jobseeker)  # Remove jobseeker from saved list
    return redirect("saved_jobseekers")

@login_required
@redirect_if_user_not_employer
def saved_jobseekers(request):
    employer = get_object_or_404(Employer, user=request.user)
    saved = employer.saved_jobseekers.all()  # Get all saved jobseekers

    return render(request, "saved_jobseekers.html", {"saved_jobseekers": saved})

@login_required
def job_recommendations(request):
    """View to display recommended jobs to a logged-in jobseeker."""
    try:
        jobseeker = Jobseeker.objects.get(user=request.user)
    except Jobseeker.DoesNotExist:
        return render(request, "job_recommendations.html", {"jobs": [], "error": "Jobseeker profile not found!"})

    jobs = job_recommendation.recommend_jobs(jobseeker)

    return render(request, "job_recommendations.html", {"jobs": jobs})

@login_required
def employer_recommendations(request):
    try:
        jobseeker = Jobseeker.objects.get(user=request.user)
    except Jobseeker.DoesNotExist:
        return render(request, "employer_recommendations.html", {"employers": [], "error": "Jobseeker profile not found!"})

    employers = recommend_employers(jobseeker)

    return render(request, "employer_recommendations.html", {"employers": employers})

@redirect_if_user_not_admin
def admin_dashboard(request):
    jobseekers = Jobseeker.objects.all()
    employers = Employer.objects.all()
    job_postings = JobPosting.objects.all()
    applications = Application.objects.all()

    sectors = Sector.objects.all()

    jobseeker_sector_counts = Jobseeker.objects.values('sector_id').annotate(count=Count('sector_id'))
    jobseeker_total_counts = jobseeker_sector_counts.aggregate(Max('count'))
    for count in jobseeker_sector_counts:
        if count['sector_id'] != None:
            count['sector_id'] = Sector.objects.get(pk=count['sector_id'])
            count['percentage'] = round((count['count'] / jobseeker_total_counts['count__max']) * 100)
    job_postings_sector_counts = JobPosting.objects.values('sector_id').annotate(count=Count('sector_id'))
    job_postings_total_counts = job_postings_sector_counts.aggregate(Max('count'))
    for count in job_postings_sector_counts:
        if count['sector_id'] != None:
            count['sector_id'] = Sector.objects.get(pk=count['sector_id'])
            count['percentage'] = round((count['count'] / job_postings_total_counts['count__max']) * 100)



    context = {
        'jobseekers' : jobseekers,
        'employers':employers,
        'job_postings':job_postings,
        'applications': applications,
        'jobseeker_sector_counts': jobseeker_sector_counts,
        'job_posting_sector_counts': job_postings_sector_counts,
        'sectors' : sectors,
    }

    return render(request, "admin_dashboard.html", context)

@login_required
@redirect_if_user_not_admin
def delete(request, model, jobseeker_id):
    model_mapping = {
        'jobseeker': Jobseeker,
        'employer': Employer,
        'job_posting': JobPosting,
    }

    if model not in model_mapping:
        return redirect('admin_dashboard')

    object = get_object_or_404(model_mapping[model], id=jobseeker_id)
    object.delete()

    messages.success(request, f'{model} succesfully deleted')

    return redirect('admin_dashboard')

@login_required
@redirect_if_user_not_admin
def deactivate_user(request, user_id):
    user = User.objects.get(id=user_id)
    user.is_active = False
    user.save()
    return redirect('admin_dashboard')

@login_required
def available_slots(request, employer_id):
    employer = get_object_or_404(Employer, id=employer_id)
    slots = InterviewSlot.objects.filter(recruiter=employer, available=True)

    return render(request, 'available_slots.html', {'employer': employer,'slots': slots})

def schedule_interview(request, jobseeker_id, slot_id):
    jobseeker = get_object_or_404(Jobseeker, id=jobseeker_id)
    employer = get_object_or_404(Employer, id=request.POST.get('employer_id'))
    slot = get_object_or_404(InterviewSlot, id=slot_id)

    # Check if the slot is available
    if not slot.available:
        return HttpResponse("Error: Slot is not available", status=400)

    # Create interview
    interview_time = timezone.make_aware(
        datetime.combine(slot.date, slot.time),
         timezone.get_current_timezone()
        )

    interview = Interview.objects.create(
        jobseeker=jobseeker,
        employer=employer,
        slot=slot,
        scheduled_time=interview_time,
        status="Scheduled"
    )

    slot.available = False
    slot.save()

    return redirect('interview_confirmation', interview_id=interview.id)

def interview_confirmation(request, interview_id):
    interview = get_object_or_404(Interview, id=interview_id)

    return render(request, 'interview_confirmation.html', {'interview': interview})


openai.api_key = os.getenv("OPENAI_API_KEY")

def generate_feedback(resume_text, job_title):
    prompt = f"""
    Analyze this resume for the job title '{job_title}' and provide structured feedback.
    Respond in this format:

    Strengths:
    - (List key strengths)

    Weaknesses:
    - (List key weaknesses)

    Improvements:
    - (Give direct suggestions)

    Resume:
    {resume_text}
    """


    response = openai.Completion.create(
        engine="text-davinci-003",
        prompt=prompt,
        max_tokens=600
    )

    return response['choices'][0]['text']



def resume_feedback(request):
    feedback_parts = {}

    if request.method == "POST":
        jobseeker_id = request.POST.get('jobseeker_id')
        job_title = request.POST.get('job_title', 'Any Job Title')

        try:
            jobseeker = Jobseeker.objects.get(id=jobseeker_id)
            resume_text = jobseeker.parsed_cv_data

            if not resume_text:
                return HttpResponse("No parsed resume data found", status=400)

            feedback = generate_feedback(resume_text, job_title)

            feedback_parts = {
                'strengths': feedback.split("Weaknesses:")[0],
                'weaknesses': feedback.split("Weaknesses:")[1].split("Improvements:")[0],
                'improvements': feedback.split("Improvements:")[1]
            }

        except Jobseeker.DoesNotExist:
            return HttpResponse("Jobseeker not found", status=404)

        except Exception as e:
            return HttpResponse("Error generating feedback. Please try again later.", status=500)

    return render(request, 'resume_feedback.html', {"feedback_parts": feedback_parts})

def leaderboard_view(request):
    leaderboard = Leaderboard.objects.all().order_by('-points')
    return render(request, 'leaderboard.html', {'leaderboard': leaderboard})

def jobseeker_stats_dashboard(request):
    jobseeker = Jobseeker.objects.get(user=request.user)

    total_jobs_applied = jobseeker.total_jobs_applied
    total_jobs_saved = jobseeker.total_jobs_saved
    average_response_rate = jobseeker.average_response_rate
    top_industries = jobseeker.top_industries

    total_applied = Application.objects.count()
    total_interviews = Application.objects.filter(status='IN').count()

    overall_average_response_rate = (total_interviews / total_applied) * 100 if total_applied > 0 else 0


    user_response_rate = jobseeker.average_response_rate

    
    context = {
        'total_jobs_applied': total_jobs_applied,
        'total_jobs_saved': total_jobs_saved,
        'average_response_rate': average_response_rate,
        'top_industries': top_industries,
        'user_response_rate': user_response_rate,
        'overall_average_response_rate': overall_average_response_rate,
    }

    return render(request, 'statistics.html', context)
