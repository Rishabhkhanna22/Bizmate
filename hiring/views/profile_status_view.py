from django.shortcuts import render
from hiring.models import Jobseeker

def jobseeker_profile_status(request):
    try:
        jobseeker = Jobseeker.objects.get(user=request.user)
    except Jobseeker.DoesNotExist:
        return render(request, 'profile_status.html', {'error': 'Jobseeker profile not found.'})

    profile_percentage = jobseeker.get_profile_completion_percentage()
    applied_jobs_count = jobseeker.application_set.count()  # Count of job applications
    total_points = jobseeker.total_points

    return render(request, 'profile.html', {
        'profile_percentage': profile_percentage,
        'applied_jobs_count': applied_jobs_count,
        'total_points': total_points,
    })
