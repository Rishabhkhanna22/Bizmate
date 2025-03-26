from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.contrib.auth.tokens import default_token_generator
from django.contrib.auth.views import PasswordResetConfirmView, update_session_auth_hash
from django.contrib.messages.views import SuccessMessageMixin
from django.shortcuts import render, redirect
from django.utils.encoding import force_str
from django.utils.http import urlsafe_base64_decode
from django.urls import reverse_lazy
from django.views.generic import TemplateView
from django.views.generic.edit import FormView

from hiring.models import Profile
from hiring.forms import UserSignInForm, EmployerSignUpForm, JobseekerSignUpForm, CompanySignUpForm
from hiring.helpers import UserIsNotAuthenticatedMixin, send_verification_email


class LandingView(UserIsNotAuthenticatedMixin, TemplateView):
    template_name = "landing.html"


class HireView(UserIsNotAuthenticatedMixin, TemplateView):
    template_name = "hire.html"


class CustomLoginView(UserIsNotAuthenticatedMixin, FormView):
    template_name = "sign_in.html"
    form_class = UserSignInForm
    success_url = reverse_lazy("home")

    def form_valid(self, form):
        user = form.cleaned_data["user"]
        login(self.request, user)
        return super().form_valid(form)


class RegisterView(UserIsNotAuthenticatedMixin, FormView):
    """Abstract class for register views. Not meant to be used directly."""
    def form_valid(self, form):
        user_type = form.save()
        send_verification_email(self.request, user_type.user)
        return render(self.request, 'email_sent.html', {'email': user_type.user.email})


class RegisterCompanyView(RegisterView):
    template_name = "register_company.html"
    form_class = CompanySignUpForm


class RegisterEmployerView(RegisterView):
    template_name = "register_employer.html"
    form_class = EmployerSignUpForm


class RegisterJobseekerView(RegisterView):
    template_name = "register_jobseeker.html"
    form_class = JobseekerSignUpForm


def verify_email(request, uidb64, token):
    try:
        uid = force_str(urlsafe_base64_decode(uidb64))
        user = User.objects.get(pk=uid)
    except (TypeError, ValueError, OverflowError, User.DoesNotExist):
        user = None

    if user and default_token_generator.check_token(user, token):
        user.is_active = True
        user.save()
        
        Profile.objects.filter(user=user).update(email_verified=True)
        
        return render(request, 'email_verified.html')
    else:
        return render(request, 'email_invalid.html')
    
class PasswordResetConfirmViewWithMessage(SuccessMessageMixin, PasswordResetConfirmView):
    success_message = "Your password has been reset successfully. Please log in with your new password."
