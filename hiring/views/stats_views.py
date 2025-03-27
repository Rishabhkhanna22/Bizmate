from django.shortcuts import render
from hiring.models import Jobseeker, Application, Sector
from hiring.helpers import redirect_if_user_not_jobseeker

"""View to show jobseeker stats"""
@redirect_if_user_not_jobseeker
def jobseeker_stats_dashboard(request):
    jobseeker = Jobseeker.objects.get(user=request.user)

    total_jobs_applied = jobseeker.total_jobs_applied
    total_jobs_saved = jobseeker.total_jobs_saved
    average_response_rate = jobseeker.average_response_rate
    top_industries = jobseeker.top_industries

    for industry in top_industries:
        industry["sector__name"] = Sector.SectorChoices(industry["sector__name"]).label

    total_applied = Application.objects.count()
    total_interviews = Application.objects.filter(status='IN').count()

    overall_average_response_rate = (total_interviews / total_applied) * 100 if total_applied > 0 else 0

    user_response_rate = jobseeker.average_response_rate

    context = {
        'total_jobs_applied': total_jobs_applied,
        'total_jobs_saved': total_jobs_saved,
        'average_response_rate': average_response_rate,
        'top_industries': top_industries,
        'user_response_rate': user_response_rate,
        'overall_average_response_rate': overall_average_response_rate,
    }

    return render(request, 'statistics.html', context)
