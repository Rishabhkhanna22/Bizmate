from django.shortcuts import redirect, get_object_or_404
from hiring.models import Jobseeker, Employer, JobPosting, Notification
from django.contrib import messages
from hiring.helpers import UserIsEmployerMixin
from django.views.generic.list import ListView
from django.views.generic.base import RedirectView
from django.urls import reverse


class InviteJobView(UserIsEmployerMixin, ListView):
    model = JobPosting
    context_object_name = "job_postings"
    template_name = 'invite_job.html'
    ordering = "-updated_at"
    
    def post(self, request, *args, **kwargs):
        self.object_list = self.get_queryset()
        context = self.get_context_data()
        return self.render_to_response(context)
    
    def get_queryset(self):
        return self.request.user.employer.company_name.jobposting_set.filter(application_is_open=True)

    def get_context_data(self, **kwargs):
        jobseeker = get_object_or_404(Jobseeker, pk=self.kwargs["jobseeker_id"])
        return {**super().get_context_data(**kwargs), "jobseeker": jobseeker}

class SendJobInviteView(UserIsEmployerMixin, RedirectView):
        
    def post(self, request, *args, **kwargs):
        self.jobseeker = get_object_or_404(Jobseeker, pk=kwargs["jobseeker_id"])
        self.company = request.user.employer.company_name
        self.job = get_object_or_404(JobPosting, id=kwargs["job_id"], company=self.company)
        
        notification_message = f"{self.company.name} invites you to apply for a position."
        Notification.objects.create(
            recipient=self.jobseeker.user,
            type=notification_message,
            job=self.job
        )

        messages.success(request, f"Invitation for '{self.job.title}' sent to {self.jobseeker.user.username}!")
        return redirect(self.get_redirect_url())
    
    def get_redirect_url(self, *args, **kwargs):
        if self.request.method == "POST":
            return reverse("search_jobseeker")
        else:
            return reverse('invite_job', kwargs={"jobseeker_id": self.kwargs["jobseeker_id"]})
