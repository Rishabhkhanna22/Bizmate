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
        return redirect('dashboard')

    form = SearchJobseekerForm(request.GET)
    jobseekers = Jobseeker.objects.all()

    if form.is_valid():
        query = form.cleaned_data.get("q", "").strip()
        skills = form.cleaned_data.get("skills", "").strip()
        experience_level = form.cleaned_data.get("experience_level")
        availability = form.cleaned_data.get("availability")
        location = form.cleaned_data.get("location", "").strip()
        sort_by = form.cleaned_data.get("sort_by")

        if query:
            if " " in query:
                first_name, last_name = query.split(" ", 1)
                jobseekers = jobseekers.filter(first_name__iexact=first_name, last_name__iexact=last_name)
            else:
                jobseekers = jobseekers.filter(
                    Q(first_name__icontains=query) | 
                    Q(last_name__icontains=query) |
                    Q(user__username__icontains=query)
                )

        if skills:
            skill_list = [skill.strip().lower() for skill in skills.split(",")]
            jobseekers = jobseekers.filter(skills__icontains=skill_list)

        if experience_level:
            jobseekers = jobseekers.filter(experience_level=experience_level)

        if availability:
            jobseekers = jobseekers.filter(availability=availability)

        if location:
            jobseekers = jobseekers.filter(location__icontains=location)

        if sort_by == "experience":
            jobseekers = jobseekers.order_by("-experience_level")  
        elif sort_by == "name":
            jobseekers = jobseekers.order_by("first_name", "last_name")

    return render(request, 'search_jobseeker.html', {'form': form, 'jobseekers': jobseekers})