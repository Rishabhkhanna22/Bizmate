from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.db.models import Q, Value as V, Count, Sum, Max
from django.db.models.functions import Concat
from django.core.mail import send_mail
from django.conf import settings
from django.utils import timezone
from datetime import datetime

import uuid
import fitz
import openai
import os
from django.http import FileResponse, HttpResponse, HttpResponseForbidden
from django.shortcuts import render, redirect, get_object_or_404
from django.urls import reverse, reverse_lazy
from django.views.generic.detail import DetailView
from django.views.generic.list import ListView
from django.views.generic.edit import FormView, DeleteView
from django.utils.timezone import now

from hiring.forms import (
    EmployerSignUpForm, JobseekerSignUpForm, SearchJobseekerForm, JobseekerProfileForm, MessageForm,
    EmployerProfileForm, CreateJobForm, FilterJobPostingsForm, ApplicationForm, RatingForm, FilterRatingForm
)
from hiring.models import (
    Jobseeker, Employer,
    JobPosting, Application, Favourite,
    Notification, Interview, InterviewSlot,
    Jobseeker, Employer, JobPosting, Application, Favourite,
    Sector, Availabilities, Location, Education,
    Notification, Company, Rating, Message, Conversation
)
from hiring.helpers import (
    _signup,
    redirect_if_user_logged_in, redirect_if_user_not_employer, redirect_if_user_not_jobseeker, redirect_if_user_not_admin, redirect_if_user_is_jobseeker,
    UserIsJobseekerMixin, UserIsNotJobseekerMixin, UserIsEmployerMixin, UserIsNotEmployerMixin, UserIsAuthenticatedMixin,
    parse_cv,
    recommend_employers, recommend_jobs, recommend_jobseekers
)



@redirect_if_user_logged_in
def landing(request):
    return render(request, 'landing.html')

@redirect_if_user_logged_in
def hire(request):
    return render(request, 'hire.html')

@redirect_if_user_logged_in
def register_employer(request):
    return _signup(request, EmployerSignUpForm, 'register_employer.html')

@redirect_if_user_logged_in
def register_jobseeker(request):
    return _signup(request, JobseekerSignUpForm, 'register_jobseeker.html')

@login_required
def home(request):
    return render(request, 'home.html')

@login_required
def job_recommendations(request):
    if Employer.objects.filter(user=request.user).exists():
        return redirect("home")
    try:
        jobseeker = Jobseeker.objects.get(user=request.user)
    except Jobseeker.DoesNotExist:
        return render(request, "job_recommendations.html", {"jobs": [], "error": "Jobseeker profile not found!"})

    jobs = recommend_jobs(jobseeker)

    return render(request, "job_recommendations.html", {"jobs": jobs})

@login_required
def employer_recommendations(request):
    if Employer.objects.filter(user=request.user).exists():
        return redirect("home")
    try:
        jobseeker = Jobseeker.objects.get(user=request.user)
    except Jobseeker.DoesNotExist:
        return render(request, "employer_recommendations.html", {"employers": [], "error": "Jobseeker profile not found!"})

    employers = recommend_employers(jobseeker)

    return render(request, "employer_recommendations.html", {"employers": employers})

@login_required
def profile(request):
    profile = None
    form = None
    if Jobseeker.objects.filter(user=request.user).exists():
        profile = Jobseeker.objects.get(user=request.user)
        if request.method == 'POST':
            form = JobseekerProfileForm(request.POST or None, request.FILES or None, instance=profile)
            if form.is_valid():
                profile = form.save()
                request.user.first_name = request.POST.get('first_name')
                request.user.last_name = request.POST.get('last_name')
                new_username = request.POST.get('username')
                if new_username and new_username != request.user.username:
                    if not User.objects.filter(username=new_username).exists():
                        request.user.username = new_username
                    else:
                        messages.error(request, "Username already exists")
                request.user.save()
                if 'cv_file' in request.FILES:
                    parse_cv(profile)
                return redirect('home')
            else:
                print("Form Errors:", form.errors)
        else:
            form = JobseekerProfileForm(instance=profile)
    elif Employer.objects.filter(user=request.user).exists():
        profile = Employer.objects.get(user=request.user)
        if request.method == 'POST':
            form = EmployerProfileForm(request.POST, request.FILES, instance=profile)
            if form.is_valid():
                profile = form.save()
                new_username = request.POST.get('username')
                if new_username and new_username != request.user.username:
                    if not User.objects.filter(username=new_username).exists():
                        request.user.username = new_username
                    else:
                        messages.error(request, "Username already exists")
                request.user.save()
                return redirect('home')
        else:
            form = EmployerProfileForm(instance=profile)
    return render(request, 'profile.html', {'form': form})

# View for account management
@login_required
def profiles(request):
    jobseeker = getattr(request.user, 'jobseeker', None)
    applications = Application.objects.filter(jobseeker=jobseeker).select_related('job_post') if jobseeker else Application.objects.none()

    status_filter = request.GET.get('status', None)
    sort_order = request.GET.get('sort', 'newest')
    applications = applications.filter(status=status_filter) if status_filter else applications
    applications = applications.order_by('-applied_at') if sort_order == 'newest' else applications.order_by('applied_at')
    return render(request, 'home.html', {'applications': applications})


@login_required
@redirect_if_user_not_employer
def invite_job(request, jobseeker_id):
    jobseeker = get_object_or_404(Jobseeker, id=jobseeker_id)
    employer = Employer.objects.get(user=request.user)
    posts = JobPosting.objects.filter(created_by=request.user)
    return render(request, 'invite_job.html', {
        'posts': posts,
        'jobseeker': jobseeker,
    })

@login_required
@redirect_if_user_not_employer
def send_job_invite(request, jobseeker_id, job_id):
    if request.method != "POST":
        return redirect('invite_job', jobseeker_id=jobseeker_id)

    employer = Employer.objects.get(user=request.user)
    jobseeker = get_object_or_404(Jobseeker, id=jobseeker_id)
    job = get_object_or_404(JobPosting, id=job_id, created_by=request.user)
    notification_message = f"{employer.company_name.name} invites you to apply for a position."

    Notification.objects.create(
         recipient=jobseeker.user,
         type=notification_message,
         job=job
    )

    messages.success(request, f"Invitation for '{job.title}' sent to {jobseeker.user.username}!")
    return redirect('search_jobseeker')


# View for account management
@login_required
def edit_profile(request):
    profile = None
    form = None
    if request.user.is_staff and 'user_id' in request.GET:
        request.user = User.objects.get(pk=request.GET.get('user_id'))
        messages.info(request, "You are admin. Edit Responsibily")
    if Jobseeker.objects.filter(user=request.user).exists():
        profile = Jobseeker.objects.get(user=request.user)
        form = JobseekerProfileForm(request.POST or None, request.FILES or None, instance=profile)
    elif Employer.objects.filter(user=request.user).exists():
        profile = Employer.objects.get(user=request.user)
        form = EmployerProfileForm(request.POST or None, request.FILES or None, instance=profile)

    employer = Employer.objects.get(user=request.user)

    jobseeker = get_object_or_404(Jobseeker, id=jobseeker_id)

    notification_message = f"{employer.company_name} invites you to apply for a position."
    Notification.objects.create(
        recipient=jobseeker.user,
        type=notification_message
    )

    messages.success(request, "Invitation sent!")
    return redirect('search_jobseeker')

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


@login_required
@redirect_if_user_not_jobseeker
def add_to_favourites(request, job_id):
    job = get_object_or_404(JobPosting, id=job_id)
    job_seeker = Jobseeker.objects.get(user=request.user)
    Favourite.objects.get_or_create(job_seeker=job_seeker, job_post=job)
    return redirect('job_detail', pk=job_id)


@login_required
@redirect_if_user_not_jobseeker
def remove_from_favourites(request, job_id):
    job = get_object_or_404(JobPosting, id=job_id)
    job_seeker = Jobseeker.objects.get(user=request.user)
    Favourite.objects.filter(job_seeker=job_seeker, job_post=job).delete()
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

    if Application.objects.filter(jobseeker=jobseeker, job_post=job).exists():
        messages.info(request, "You have already applied for this job.")
        return redirect('job_detail', pk=job_id)

    application = Application(jobseeker=jobseeker, job_post=job)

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
def applications(request):
    jobseeker = getattr(request.user, 'jobseeker', None) if request.user.is_authenticated else None
    applications = Application.objects.filter(jobseeker=jobseeker).select_related('job_post') if jobseeker else Application.objects.none()

    status_filter = request.GET.get('status', None)
    sort_order = request.GET.get('sort', 'newest')
    applications = applications.filter(status=status_filter) if status_filter else applications
    applications = applications.order_by('-applied_at') if sort_order == 'newest' else applications.order_by('applied_at')
    return render(request, 'applications.html', {'applications': applications})

@login_required
def job_detail(request, job_id):
    job = get_object_or_404(JobPosting, id=job_id)
    return render(request, 'job_detail.html', {'job': job})

@login_required
@redirect_if_user_not_employer
def post(request):
    if not Employer.objects.filter(user=request.user).exists():
        return redirect('home')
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
    return render(request, 'post.html', {'form': form})

@login_required
@redirect_if_user_is_jobseeker
def edit_job(request, job_id):
    if not JobPosting.objects.filter(id=job_id).exists():
        messages.error(request, "Job Listing does not exist")
        return redirect('home')
    job = JobPosting.objects.get(id=job_id)
    if request.user.is_staff:
        messages.info(request, "You are admin. Edit Responsibily")
    elif not job.created_by == request.user:
        messages.error(request, "You are not the creator of this job listing.")
        return redirect('home')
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
            return ("-availabilities",)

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
        if hasattr(self.request.user, 'employer'):
            context['saved_jobseeker_ids'] = list(
                self.request.user.employer.saved_jobseekers.values_list('id', flat=True)
            )
        else:
            context['saved_jobseeker_ids'] = []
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


class JobPostView(UserIsEmployerMixin, DetailView):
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
    return redirect("search_jobseeker")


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
        job_post__created_by=request.user
    ).select_related('job_post', 'jobseeker', 'jobseeker__user')
    return render(request, 'view_applicants.html', {'applications': applications})

def job_recommendations(request):
    if Employer.objects.filter(user=request.user).exists():
        return redirect("dashboard")
    try:
        jobseeker = Jobseeker.objects.get(user=request.user)
    except Jobseeker.DoesNotExist:
        return render(request, "job_recommendations.html", {"jobs": [], "error": "Jobseeker profile not found!"})

    jobs = recommend_jobs(jobseeker)

    return render(request, "job_recommendations.html", {"jobs": jobs})

@login_required
def employer_recommendations(request):
    if Employer.objects.filter(user=request.user).exists():
        return redirect("dashboard")
    try:
        jobseeker = Jobseeker.objects.get(user=request.user)
    except Jobseeker.DoesNotExist:
        return render(request, "employer_recommendations.html", {"employers": [], "error": "Jobseeker profile not found!"})

    employers = recommend_employers(jobseeker)

    return render(request, "employer_recommendations.html", {"employers": employers})

@login_required
def jobseeker_recommendations(request):
    if not Employer.objects.filter(user=request.user).exists():
        return redirect("dashboard")

    try:
        employer = Employer.objects.get(user=request.user)
    except Employer.DoesNotExist:
        return render(request, "jobseeker_recommendations.html", {"jobseekers": [], "error": "Employer profile not found!"})

    jobseekers = recommend_jobseekers(employer)

    return render(request, "jobseeker_recommendations.html", {"jobseekers": jobseekers})


def admin_dashboard(request):
    jobseekers = Jobseeker.objects.all()
    employers = Employer.objects.all()
    posts = JobPosting.objects.all()
    applications = Application.objects.all()
    companies = Company.objects.all()

    sectors = Sector.objects.all()

    jobseeker_sector_counts = Jobseeker.objects.values('sector_id').annotate(count=Count('sector_id'))
    jobseeker_total_counts = jobseeker_sector_counts.aggregate(Max('count'))
    for count in jobseeker_sector_counts:
        if count['sector_id'] != None:
            count['sector_id'] = Sector.objects.get(pk=count['sector_id'])
            count['percentage'] = round((count['count'] / jobseeker_total_counts['count__max']) * 100)
    posts_sector_counts = JobPosting.objects.values('sector_id').annotate(count=Count('sector_id'))
    posts_total_counts = posts_sector_counts.aggregate(Max('count'))
    for count in posts_sector_counts:
        if count['sector_id'] != None:
            count['sector_id'] = Sector.objects.get(pk=count['sector_id'])
            count['percentage'] = round((count['count'] / job_postings_total_counts['count__max']) * 100)

    employer_company_counts = Employer.objects.values('company_name_id').annotate(count=Count('company_name_id'))
    employer_company_total_counts = employer_company_counts.aggregate(Max('count'))
    for count in employer_company_counts:
        if count['company_name_id'] != None:
            count['company_name_id'] = Company.objects.get(pk=count['company_name_id'])
            count['percentage'] = round((count['count'] / employer_company_total_counts['count__max']) * 100)




    context = {
        'jobseekers' : jobseekers,
        'employers':employers,
        'posts':posts,
        'applications': applications,
        'jobseeker_sector_counts': jobseeker_sector_counts,
        'job_posting_sector_counts': job_postings_sector_counts,
        'employer_company_counts': employer_company_counts,
        'sectors' : sectors,
        'companies': companies,
    }

    return render(request, "admin_dashboard.html", context)

@login_required
@redirect_if_user_not_admin
def delete(request, model, id):
    model_mapping = {
        'jobseeker': Jobseeker,
        'employer': Employer,
        'job_post': JobPosting,
    }

    if model not in model_mapping:
        return redirect('admin_dashboard')

    object = get_object_or_404(model_mapping[model], id=id)
    if model != 'job_post':
        # Delete user it inherits
        User.objects.get(id=object.user.id).delete()
    else:
        object.delete()

    messages.success(request, f'{model} successfully deleted')

    return redirect('admin_dashboard')

@login_required
@redirect_if_user_not_admin
def toggle_active(request, user_id, choice):
    user = get_object_or_404(User, id=user_id)
    if choice == 'activate':
        user.is_active = True
        message = "User made active"
    else:
        user.is_active = False
        message = "User made inactive"
    user.save()

    messages.success(request, message)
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

def jobseeker_profile_status(request):
    try:
        jobseeker = Jobseeker.objects.get(user=request.user)
    except Jobseeker.DoesNotExist:
        return render(request, 'profile_status.html', {'error': 'Jobseeker profile not found.'})

    profile_percentage = jobseeker.get_profile_completion_percentage()
    applied_jobs_count = jobseeker.application_set.count()  # Count of job applications
    total_points = jobseeker.total_points

    return render(request, 'profile_status.html', {
        'profile_percentage': profile_percentage,
        'applied_jobs_count': applied_jobs_count,
        'total_points': total_points,
    })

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


class RatingFormView(UserIsJobseekerMixin, FormView):
    template_name = "rating_form.html"
    model = Rating
    form_class = RatingForm

    def setup(self, request, *args, **kwargs):
        super().setup(request, *args, **kwargs)
        self.jobseeker = Jobseeker.objects.get(user=self.request.user)
        self.company = get_object_or_404(Company, pk=self.kwargs['company_id'])

    def form_valid(self, form):
        rating = form.save(commit=False)
        rating.jobseeker = self.jobseeker
        rating.company = self.company
        rating.save()
        return redirect(rating.get_absolute_url())


    def get_context_data(self, **kwargs):
        return {**super().get_context_data(**kwargs), 'company': self.company}

    def get_form_kwargs(self):
        form_kwargs = super().get_form_kwargs()

        if (Rating.objects.filter(jobseeker=self.jobseeker, company=self.company).exists()):
            form_kwargs['instance'] = Rating.objects.get(jobseeker=self.jobseeker, company=self.company)

        return form_kwargs

class RatingDetailView(UserIsAuthenticatedMixin, DetailView):
    queryset = Rating.objects.all()

class RatingListView(UserIsAuthenticatedMixin, ListView):
    model = Rating
    paginate_by = 25
    #template_name = ''

    def get_ordering(self):
        return self.request.GET.get("sort", "-created_at")

    def get_queryset(self):
        queryset = super().get_queryset()
        # Title and description
        if query := self.request.GET.get("query"):
            queryset = queryset.filter(Q(company__name__icontains=query))
        # Filters
        if (form := FilterRatingForm(self.request.GET)).is_valid():
            queryset = queryset.filter(**form.cleaned_data)
        else:
            return self.model.objects.none()

        return queryset

    def get_context_data(self, **kwargs):
        return {**super().get_context_data(), "form": FilterRatingForm(self.request.GET)}

class CompanyRatingListView(UserIsEmployerMixin, RatingListView):

    def get_queryset(self):
        return super().get_queryset().filter(company=self.request.user.employer.company_name)

    def get_context_data(self, **kwargs):
        return {**super().get_context_data(), "title": f'Ratings for {self.request.user.employer.company_name.name}'}

class JobseekerRatingListView(UserIsJobseekerMixin, RatingListView):

    def get_queryset(self):
        return super().get_queryset().filter(jobseeker=self.request.user.jobseeker)

    def get_context_data(self, **kwargs):
        return {**super().get_context_data(), "title": "My Ratings"}

class DeleteRatingView(UserIsNotEmployerMixin, DeleteView):
    model = Rating
    success_url = reverse_lazy('list_rating')

    def get_queryset(self):
        queryset = super().get_queryset()
        if jobseeker := self.request.user.jobseeker:
            return queryset.filter(jobseeker=jobseeker)
        else:
            return queryset

@login_required
def message_list(request):
    conversations = Conversation.objects.filter(participants=request.user)

    conversation_data = []
    for conversation in conversations:
        other_user = conversation.participants.exclude(id=request.user.id).first()
        if other_user:
            conversation_data.append({
                "conversation": conversation,
                "other_user": other_user
            })

    return render(request, 'message_list.html', {
        'conversations': conversation_data
        })

@login_required
def conversation_detail(request, user_id):
    other_user = get_object_or_404(User, id=user_id)
    conversation = Conversation.objects.filter(participants=request.user).filter(participants=other_user).first()

    if not conversation:
        return HttpResponseForbidden("You do not have permission to access this conversation.")

    messages = Message.objects.filter(conversation=conversation).order_by('timestamp')

    return render(request, 'conversation_detail.html', {
        'conversation': conversation,
        'messages': messages,
        'other_user': other_user
        })

@login_required
def send_message(request, user_id):
    sender = request.user
    recipient = get_object_or_404(User, id=user_id)

    conversation = Conversation.objects.filter(participants=sender).filter(participants=recipient).first()

    if not conversation:
        conversation = Conversation.objects.create()
        conversation.participants.set([sender, recipient])

    if request.method == "POST":
        content = request.POST.get("content")
        if content:
            Message.objects.create(conversation=conversation,
                                   sender=sender,
                                   receiver=recipient,
                                   content=content,
                                   )
            return redirect("message_detail", user_id=recipient.id)

    return render(request, "send_message.html", {
        "recipient": recipient,
        "conversation": conversation
        })

@login_required
def start_conversation(request):
    query = request.GET.get("query", "")
    users = User.objects.exclude(id=request.user.id)

    if query:
        users = users.filter(username__icontains=query)

    return render(request, "start_conversation.html", {"users": users})
