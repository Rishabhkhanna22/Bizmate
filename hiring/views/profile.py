from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.http import FileResponse, HttpResponse
from django.shortcuts import render, redirect, get_object_or_404
from hiring.forms import JobseekerProfileForm, EmployerProfileForm
from hiring.models import Jobseeker, Employer
from hiring.helpers import redirect_if_user_not_jobseeker, log_admin_action
    

@login_required
def edit_profile(request):
    profile = None
    form = None
    user = request.user
    if request.user.is_staff and 'user_id' in request.GET:
        user = get_object_or_404(User, id=request.GET.get('user_id'))
        messages.info(request, "You are an admin. Edit Responsibily")
    if Jobseeker.objects.filter(user=user).exists():
        profile = Jobseeker.objects.get(user=user)
        form = JobseekerProfileForm(request.POST or None, request.FILES or None, instance=profile)
    elif Employer.objects.filter(user=user).exists():
        profile = Employer.objects.get(user=user)
        form = EmployerProfileForm(request.POST or None, request.FILES or None, instance=profile)

    if profile is None:
        return redirect('dashboard')

    if request.method == 'POST' and form.is_valid():
        profile = form.save()
        if request.user.is_staff:
            log_admin_action(request.user, "EDIT", getattr(user, 'jobseeker', None) or getattr(user, 'employer', None))
        if 'cv_file' in request.FILES:
            profile.parse_cv()
        return redirect('dashboard')  
    return render(request, 'edit_profile.html', {'form': form})

@login_required
@redirect_if_user_not_jobseeker
def download_cv(request):
    jobseeker = get_object_or_404(Jobseeker, user=request.user)
    if not jobseeker.cv_file or not jobseeker.cv_file.name:
        return HttpResponse("No CV uploaded", status=404)
    return FileResponse(jobseeker.cv_file.open(), as_attachment=True)