from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.http import FileResponse, HttpResponse
from django.shortcuts import render, redirect, get_object_or_404
from hiring.forms import JobseekerProfileForm, EmployerProfileForm
from hiring.models import Jobseeker, Employer
from hiring.helpers import redirect_if_user_not_jobseeker, log_admin_action, UserIsAuthenticatedMixin
from django.contrib.auth import logout
from django.views.generic.edit import FormView
from django.urls import reverse
from django.views.generic.base import RedirectView

"""View to show the profile page"""
class ProfileFormView(UserIsAuthenticatedMixin, FormView):
    template_name = "profile.html"
    success_url = "home"
    
    def setup(self, request, *args, **kwargs):
        self._set_user(request)
        return super().setup(request, *args, **kwargs)

    def dispatch(self, request, *args, **kwargs):
        if hasattr(self, "admin_redirect"):
            return redirect(self.get_success_url())
        
        return super().dispatch(request, *args, **kwargs)

    def get_form_class(self):
        if hasattr(self.user, "jobseeker"):
            return JobseekerProfileForm
        else:
            return EmployerProfileForm
    
    def get_form_kwargs(self):
        form_kwargs = super().get_form_kwargs()
        if hasattr(self.user, "jobseeker"):
            form_kwargs['instance'] = self.user.jobseeker
        else:
            form_kwargs['instance'] = self.user.employer
        
        return form_kwargs

    def form_valid(self, form):
        profile = form.save()
        return redirect(self.get_success_url())

    def get_context_data(self, **kwargs):
        return {**super().get_context_data(**kwargs), 'user' : self.user}

    def _set_user(self, request):
        self.user = request.user
        if self.user.is_staff:
            self.success_url = "admin_dashboard"
            if user_id := request.GET.get('user_id'):
                self.user = get_object_or_404(User, id=user_id)
                messages.info(request, "You are an admin. You can edit")
            else:
                self.admin_redirect = True

@login_required
@redirect_if_user_not_jobseeker
# To download the cv if user is a jobseeker
def download_cv(request):
    jobseeker = get_object_or_404(Jobseeker, user=request.user)
    if not jobseeker.cv_file or not jobseeker.cv_file.name:
        return HttpResponse("No CV uploaded", status=404)
    return FileResponse(jobseeker.cv_file.open(), as_attachment=True)

"""View to delete your profile and account"""
class DeleteAccountView(UserIsAuthenticatedMixin, RedirectView):
    pattern_name = "profile"

    def post(self, request, *args, **kwargs):
        user = request.user
        logout(request)
        user.delete()
        messages.success(request, "Your account has been deleted.")
        return redirect('landing')