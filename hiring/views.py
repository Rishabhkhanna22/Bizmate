from django.shortcuts import render, redirect
from django.contrib.auth import login
from django.contrib.auth.models import User
from .models import Jobseeker, Employer
from .forms import EmployerSignUpForm, JobseekerSignUpForm

# View for the landing page
def landing(request):
    return render(request, 'landing.html')

def account_type(request):
    return render(request, 'account_type.html')

# View for the dashboard page
def dashboard(request):
    return render(request, 'dashboard.html')

# View for employer signup page
def employer_signup(request):
    if request.method == 'POST':
        form = EmployerSignUpForm(request.POST)
        if form.is_valid():
            # Create a new user with the submitted username and password
            user = User.objects.create_user(username=form.cleaned_data['username'], password=form.cleaned_data['password'])
            # Create a new Employer profile
            Employer.objects.create(user=user, company_name=form.cleaned_data['company_name'], about='')
            # Log in the new user
            login(request, user)
            return redirect('dashboard')
    else:
        form = EmployerSignUpForm()
    return render(request, 'employer_signup.html', {'form': form})

# View for jobseeker signup page
def jobseeker_signup(request):
    if request.method == 'POST':
        form = JobseekerSignUpForm(request.POST)
        if form.is_valid():
            # Create a new user with the submitted username and password
            user = User.objects.create_user(username=form.cleaned_data['username'], password=form.cleaned_data['password'])
            # Create a new Jobseeker profile
            Jobseeker.objects.create(user=user, first_name=form.cleaned_data['first_name'], last_name=form.cleaned_data['last_name'])
            # Log in the new user
            login(request, user)
            return redirect('dashboard')
    else:
        form = JobseekerSignUpForm()
    return render(request, 'jobseeker_signup.html', {'form': form})
