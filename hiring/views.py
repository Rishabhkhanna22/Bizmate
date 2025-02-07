from django.shortcuts import render, redirect
from django.contrib.auth import login
from django.contrib.auth.models import User
from .models import Jobseeker, Employer, Application
from .forms import SignUpForm

def landing(request):
    return render(request, 'landing.html')

def dashboard(request):
    jobseeker = getattr(request.user, 'jobseeker', None) if request.user.is_authenticated else None
    applications = Application.objects.filter(jobseeker=jobseeker) if jobseeker else []
    return render(request, 'dashboard.html', {'applications': applications})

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