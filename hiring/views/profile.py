from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.http import FileResponse, HttpResponse
from django.shortcuts import render, redirect, get_object_or_404
from hiring.forms import JobseekerProfileForm, EmployerProfileForm
from hiring.models import Jobseeker, Employer
from hiring.helpers import redirect_if_user_not_jobseeker, log_admin_action
    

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
                    profile.parse_cv()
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

@login_required
@redirect_if_user_not_jobseeker
def download_cv(request):
    jobseeker = get_object_or_404(Jobseeker, user=request.user)
    if not jobseeker.cv_file or not jobseeker.cv_file.name:
        return HttpResponse("No CV uploaded", status=404)
    return FileResponse(jobseeker.cv_file.open(), as_attachment=True)