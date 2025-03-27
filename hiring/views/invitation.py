from django.views.generic import ListView, View
from django.shortcuts import get_object_or_404, redirect
from django.contrib import messages

from hiring.models.user import Jobseeker
from hiring.models.job import JobPosting
from hiring.models.notification import Notification
from hiring.helpers import UserIsEmployerMixin

"""View to display a list of open job postings"""
class InviteJobView(UserIsEmployerMixin, ListView):
    template_name = 'invite_job.html'
    context_object_name = 'job_postings'
    ordering = "-updated_at"
    
    # Handles POST requests
    def post(self, request, *args, **kwargs):
        self.object_list = self.get_queryset()
        context = self.get_context_data()
        return self.render_to_response(context)
    
    # Fetch job postings from the employer's company that are open for applications
    def get_queryset(self):
        return self.request.user.employer.company_name.jobposting_set.filter(application_is_open=True)
    
    # Add the jobseeker to the context 
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        jobseeker_id = self.kwargs.get('jobseeker_id')
        context['jobseeker'] = get_object_or_404(Jobseeker, pk=jobseeker_id)
        return context

"""View to handle sending a job invite to a jobseeker"""
class SendJobInviteView(UserIsEmployerMixin, View):
    def post(self, request, jobseeker_id, job_id):
        jobseeker = get_object_or_404(Jobseeker, pk=jobseeker_id)
        job = get_object_or_404(JobPosting, pk=job_id)
        
        # Create a notification for the jobseeker about the job invitation
        Notification.objects.create(
            type=Notification.INVITE,
            recipient=jobseeker.user,
            job_posting=job
        )
        messages.success(request, f"Invitation sent to {jobseeker.user.get_full_name()} for {job.title}")
        return redirect('invite_job', jobseeker_id=jobseeker_id)
