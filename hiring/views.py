from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login
from django.contrib.auth.models import User
from .models import Jobseeker, Employer, Notification
from .forms import SignUpForm

def landing(request):
    return render(request, 'landing.html')

def dashboard(request):
    return render(request, 'dashboard.html')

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
