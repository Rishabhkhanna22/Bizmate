from django.shortcuts import render, redirect
from django.contrib.auth import login
from .forms import EmployerSignUpForm, JobseekerSignUpForm, SearchJobseekerForm
from .models import Jobseeker, Employer
from django.db.models import Q
from django.contrib.auth.decorators import login_required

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

# View for the search jobseeker query
@login_required
def search_jobseeker(request):
    if not Employer.objects.filter(user=request.user).exists():
        return redirect('dashboard')  # Redirect non-employers

    form = SearchJobseekerForm(request.GET)  # Bind form to GET request data
    jobseekers = Jobseeker.objects.all()

    if form.is_valid():
        query = form.cleaned_data.get("q")
        if query:
            if " " in query:  # Full name search
                first_name, last_name = query.split(" ", 1)
                jobseekers = jobseekers.filter(Q(first_name__iexact=first_name) & Q(last_name__iexact=last_name))
            else:
                jobseekers = jobseekers.filter(
                    Q(first_name__icontains=query) | 
                    Q(last_name__icontains=query) |
                    Q(user__username__icontains=query)  
                )

    return render(request, 'search_jobseeker.html', {'form': form, 'jobseekers': jobseekers})
