from django.shortcuts import render, redirect
from django.contrib.auth import login
from .forms import EmployerSignUpForm, JobseekerSignUpForm, JobseekerProfileForm, EmployerProfileForm, CVForm
from .models import Jobseeker, Employer, CV
from django.contrib.auth.decorators import login_required
from django.http import FileResponse, HttpResponse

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
# View for account management
def edit_profile(request):
    if Jobseeker.objects.filter(user=request.user).exists():
        profile = Jobseeker.objects.get(user=request.user)
        form = JobseekerProfileForm(instance=profile)
    elif Employer.objects.filter(user=request.user).exists():
        profile = Employer.objects.get(user=request.user)
        form = EmployerProfileForm(instance=profile)
    else:
        return redirect('dashboard') 

    if request.method == 'POST':
        if Jobseeker.objects.filter(user=request.user).exists():
            form = JobseekerProfileForm(request.POST, request.FILES, instance=profile)
        else:
            form = EmployerProfileForm(request.POST, request.FILES, instance=profile)

        if form.is_valid():
            form.save()
            return redirect('dashboard')

    return render(request, 'edit_profile.html', {'form': form})

@login_required
# View for uploading CV
def upload_cv(request):
    cv, created = CV.objects.get_or_create(user=request.user)
    form = CVForm(instance=cv)

    if request.method == 'POST':
        form = CVForm(request.POST, request.FILES, instance=cv)
        if form.is_valid():
            form.save()
            return redirect('dashboard')

    return render(request, 'upload_cv.html', {'form': form})

@login_required
# View for downloading CV
def download_cv(request):
    cv = CV.objects.filter(user=request.user).first()
    if not cv or not cv.file:
        return HttpResponse("No CV uploaded", status=404)

    return FileResponse(cv.file.open(), as_attachment=True)