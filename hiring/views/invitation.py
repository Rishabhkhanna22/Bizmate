from django.contrib.auth.decorators import login_required
from hiring.helpers import redirect_if_user_not_employer
from django.shortcuts import render, redirect, get_object_or_404
from hiring.models import Jobseeker, Employer, JobPosting, Notification
from django.contrib import messages

@login_required
@redirect_if_user_not_employer
def invite_job_for_jobseeker(request, jobseeker_id):
    jobseeker = get_object_or_404(Jobseeker, id=jobseeker_id)
    employer = Employer.objects.get(user=request.user)
    job_postings = JobPosting.objects.filter(created_by=request.user)
    return render(request, 'select_job_for_invite.html', {
        'job_postings': job_postings,
        'jobseeker': jobseeker,
    })


@login_required
@redirect_if_user_not_employer
def send_job_invite(request, jobseeker_id, job_id):
    if request.method != "POST":
        return redirect('invite_job_for_jobseeker', jobseeker_id=jobseeker_id)

    employer = Employer.objects.get(user=request.user)
    jobseeker = get_object_or_404(Jobseeker, id=jobseeker_id)
    job = get_object_or_404(JobPosting, id=job_id, created_by=request.user)
    notification_message = f"{employer.company_name.name} invites you to apply for a position."

    Notification.objects.create(
         recipient=jobseeker.user,
         type=notification_message,
         job=job
    )

    messages.success(request, f"Invitation for '{job.title}' sent to {jobseeker.user.username}!")
    return redirect('search_jobseeker')