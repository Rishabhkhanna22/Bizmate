from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login
from django.contrib.auth.models import User
from .models import Jobseeker, Employer, Notification
from .forms import UserSignUpForm
from .forms import EmployerSignUpForm, JobseekerSignUpForm, SearchJobseekerForm
from .models import Jobseeker, Employer
from django.contrib.auth.decorators import login_required
from django.contrib import messages


# View for the landing page
def landing(request):
    return render(request, 'landing.html')

def account_type(request):
    return render(request, 'account_type.html')

# View for employer signup page
def employer_signup(request):
    if request.method == 'POST':
        form = EmployerSignUpForm(request.POST)
        if form.is_valid():
            employer = form.save()
            login(request, employer.user)
            return redirect('dashboard')
    else:
        form = EmployerSignUpForm()
    return render(request, 'employer_signup.html', {'form': form})

# View for jobseeker signup page
def jobseeker_signup(request):
    if request.method == 'POST':
        form = JobseekerSignUpForm(request.POST)
        if form.is_valid():
            jobseeker = form.save()
            login(request, jobseeker.user)
            return redirect('dashboard')
    else:
        form = JobseekerSignUpForm()
    return render(request, 'jobseeker_signup.html', {'form': form})

# View for the dashboard page
def dashboard(request):
    return render(request, 'dashboard.html')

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

def signup(request):
    if request.method == 'POST':
        form = SignUpForm(request.POST)
        if form.is_valid():
            user = User.objects.create_user(username=form.cleaned_data['username'], password=form.cleaned_data['password'])
            role = form.cleaned_data['role']
            if role == 'jobseeker':
                Jobseeker.objects.create(user=user, name=form.cleaned_data['name'])
            elif role == 'employer':
                Employer.objects.create(user=user, name=form.cleaned_data['name'])
            login(request, user)
            return redirect('jobs' if role == 'jobseeker' else 'adverts')
    else:
        form = SignUpForm()
    return render(request, 'signup.html', {'form': form})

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
