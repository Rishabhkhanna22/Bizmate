from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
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
from django.utils.timezone import now

from hiring.forms import (
    EmployerSignUpForm, JobseekerSignUpForm,
    SearchJobseekerForm, JobseekerProfileForm,
    EmployerProfileForm,
    CreateJobForm, FilterJobPostingsForm,
    ApplicationForm, MessageForm
)
from hiring.models import (
    Jobseeker, Employer,
    JobPosting, Application, Favourite,
    Sector, Availability, Location, Education,
    Notification, Company, Message, Conversation
)
from hiring.helpers import (
    _signup,
    redirect_if_user_logged_in, redirect_if_user_not_employer, redirect_if_user_not_jobseeker, redirect_if_user_not_admin, redirect_if_user_is_jobseeker,
    UserIsJobseekerMixin, UserIsNotJobseekerMixin, UserIsEmployerMixin, UserIsNotEmployerMixin,
    parse_cv,
    recommend_employers, recommend_jobs,
)


@redirect_if_user_logged_in
def landing(request):
    return render(request, 'landing.html')


@redirect_if_user_logged_in
def account_type(request):
    return render(request, 'account_type.html')


@redirect_if_user_logged_in
def employer_signup(request):
    return _signup(request, EmployerSignUpForm, 'employer_signup.html')


@redirect_if_user_logged_in
def jobseeker_signup(request):
    return _signup(request, JobseekerSignUpForm, 'jobseeker_signup.html')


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
def invite_job_for_jobseeker(request, jobseeker_id):
    jobseeker = get_object_or_404(Jobseeker, id=jobseeker_id)
    employer = Employer.objects.get(user=request.user)
    job_postings = JobPosting.objects.filter(created_by=request.user)
    return render(request, 'select_job_for_invite.html', {
        'job_postings': job_postings,
        'jobseeker': jobseeker,
    })


@login_required
@redirect_if_user_not_employer
def send_job_invite(request, jobseeker_id, job_id):
    if request.method != "POST":
        return redirect('invite_job_for_jobseeker', jobseeker_id=jobseeker_id)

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

@login_required
def edit_profile(request):
    profile = None
    form = None
    if Jobseeker.objects.filter(user=request.user).exists():
        profile = Jobseeker.objects.get(user=request.user)
        form = JobseekerProfileForm(request.POST or None, request.FILES or None, instance=profile)
    elif Employer.objects.filter(user=request.user).exists():
        profile = Employer.objects.get(user=request.user)
        form = EmployerProfileForm(request.POST or None, request.FILES or None, instance=profile)

    if profile is None:
        return redirect('dashboard')

    if request.method == 'POST':
        if form.is_valid():
            form.save()
            if 'cv_file' in request.FILES:
                parse_cv(profile)
            return redirect('dashboard')  
    return render(request, 'edit_profile.html', {'form': form})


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


@login_required
@redirect_if_user_not_jobseeker
def view_favourites(request):
    job_seeker = Jobseeker.objects.get(user=request.user)
    favourites = Favourite.objects.filter(job_seeker=job_seeker)
    return render(request, 'favourites.html', {'favourites': favourites})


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
    context = {'form': form, 'job_id': job_id}
    return render(request, 'edit_job.html', context)


@login_required
@redirect_if_user_not_employer
def list_employer_jobs(request):
    job_postings = JobPosting.objects.filter(created_by=request.user)
    context = {'job_postings': job_postings}
    return render(request, 'list_employer_jobs.html', context)


class SearchJobseekerView(UserIsNotJobseekerMixin, ListView):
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


class JobPostingsView(UserIsNotEmployerMixin, ListView):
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
        if (form := FilterJobPostingsForm(self.request.GET)).is_valid():
            queryset = queryset.filter(**form.cleaned_data)
        else:
            return self.model.objects.none()
        # Employer (only available from employer detail page)
        if created_by_id := self.request.GET.get("created_by_id"):
            queryset = queryset.filter(created_by_id=created_by_id)

        return queryset.distinct()

    def get_context_data(self, **kwargs):
        return {**super().get_context_data(), "form": FilterJobPostingsForm(self.request.GET)}


class JobPostingDetailView(UserIsNotEmployerMixin, DetailView):
    model = JobPosting
    template_name = "job_detail.html"


class EmployerListView(UserIsJobseekerMixin, ListView):
    model = Employer
    template_name = "employer_list.html"
    paginate_by = 25
    ordering = ["company_name"]

    def get_queryset(self):
        if query := self.request.GET.get("query"):
            return super().get_queryset().filter(company_name__icontains=query)
        return super().get_queryset()


class EmployerDetailView(UserIsJobseekerMixin, DetailView):
    model = Employer
    template_name = "employer_detail.html"


class JobseekerDetailView(UserIsNotJobseekerMixin, DetailView):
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
def delete(request, model, id):
    model_mapping = {
        'jobseeker': Jobseeker,
        'employer': Employer,
        'job_posting': JobPosting,
    }

    if model not in model_mapping:
        return redirect('admin_dashboard')

    object = get_object_or_404(model_mapping[model], id=id)
    if model != 'job_posting':
        # Delete user it inherits
        User.objects.get(id=object.user.id).delete()
    else:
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
        return render(request, 'conversation_detail.html', {
            'conversation': None, 
            'error': 'No conversation found. Start a new one by sending a message.',
            'other_user': other_user
            })
    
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
