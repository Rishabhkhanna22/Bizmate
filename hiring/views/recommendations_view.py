from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect
from hiring.models import Jobseeker, Employer
from hiring.helpers import recommend_employers, recommend_jobs, recommend_jobseekers

@login_required
def job_recommendations(request):
    if Employer.objects.filter(user=request.user).exists():
        return redirect("dashboard")
    try:
        jobseeker = Jobseeker.objects.get(user=request.user)
    except Jobseeker.DoesNotExist:
        return render(request, "job_recommendations.html", {"jobs": [], "error": "Jobseeker profile not found!"})

    jobs = recommend_jobs(jobseeker)
    
    return render(request, "job_recommendations.html", {"jobs": jobs})

@login_required
def employer_recommendations(request):
    if Employer.objects.filter(user=request.user).exists():
        return redirect("dashboard")
    try:
        jobseeker = Jobseeker.objects.get(user=request.user)
    except Jobseeker.DoesNotExist:
        return render(request, "employer_recommendations.html", {"employers": [], "error": "Jobseeker profile not found!"})

    employers = recommend_employers(jobseeker) 
    
    return render(request, "employer_recommendations.html", {"employers": employers})

@login_required
def jobseeker_recommendations(request):
    if not Employer.objects.filter(user=request.user).exists():
        return redirect("dashboard")
    
    try:
        employer = Employer.objects.get(user=request.user)
    except Employer.DoesNotExist:
        return render(request, "jobseeker_recommendations.html", {"jobseekers": [], "error": "Employer profile not found!"})

    jobseekers = recommend_jobseekers(request.user)
    
    return render(request, "jobseeker_recommendations.html", {"jobseekers": jobseekers})
