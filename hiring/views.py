from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from .models import JobPosting, Favourite, Application

@login_required
def add_to_favourites(request, job_id):
    job = get_object_or_404(JobPosting, id=job_id)
    job_seeker = request.user.jobseeker
    Favourite.objects.get_or_create(job_seeker=job_seeker, job_posting=job)
    return redirect('job_detail', job_id=job_id)

@login_required
def remove_from_favourites(request, job_id):
    job = get_object_or_404(JobPosting, id=job_id)
    job_seeker = request.user.jobseeker
    Favourite.objects.filter(job_seeker=job_seeker, job_posting=job).delete()
    return redirect('job_detail', job_id=job_id)

@login_required
def view_favourites(request):
    job_seeker = request.user.jobseeker
    favourites = Favourite.objects.filter(job_seeker=job_seeker)
    return render(request, 'favourites.html', {'favourites': favourites})

@login_required
def apply_for_job(request, job_id):
    job = get_object_or_404(JobPosting, id=job_id)
    job_seeker = request.user.jobseeker
    Application.objects.get_or_create(job_seeker=job_seeker, job_posting=job)
    return redirect('job_detail', job_id=job_id)

@login_required
def job_detail(request, job_id):
    job = get_object_or_404(JobPosting, id=job_id)
    return render(request, 'job_detail.html', {'job': job})
