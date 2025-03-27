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

# View for the landing page for non-authenticated users
class LandingView(UserIsNotAuthenticatedMixin, TemplateView):
    template_name = "landing.html"

# "Hire" landing page for employers before they sign up
class HireView(UserIsNotAuthenticatedMixin, TemplateView):
    template_name = "hire.html"

# Custom login view using a form
class CustomLoginView(UserIsNotAuthenticatedMixin, FormView):
    template_name = "sign_in.html"
    form_class = UserSignInForm
    success_url = reverse_lazy("home")

    def form_valid(self, form):
        # Log the user in if the form is valid
        user = form.cleaned_data["user"]
        login(self.request, user)
        return super().form_valid(form)

# Abstract base class for all user registration views
class RegisterView(UserIsNotAuthenticatedMixin, FormView):
    """Abstract class for register views. Not meant to be used directly."""
    def form_valid(self, form):
        # Save user instance and send verification email
        user_type = form.save()
        send_verification_email(self.request, user_type.user)
        return render(self.request, 'email_sent.html', {'email': user_type.user.email})

# Company registration view
class RegisterCompanyView(RegisterView):
    template_name = "register_company.html"
    form_class = CompanySignUpForm

# Employer registration view
class RegisterEmployerView(RegisterView):
    template_name = "register_employer.html"
    form_class = EmployerSignUpForm

# Jobseeker registration view
class RegisterJobseekerView(RegisterView):
    template_name = "register_jobseeker.html"
    form_class = JobseekerSignUpForm

# Handle email verification when user clicks on the verification link in the email
def verify_email(request, uidb64, token):
    try:
        # Decode user ID
        uid = force_str(urlsafe_base64_decode(uidb64))
        user = User.objects.get(pk=uid)
    except (TypeError, ValueError, OverflowError, User.DoesNotExist):
        user = None

    # if token is valid, activate the user and mark their email as verified
    if user and default_token_generator.check_token(user, token):
        user.is_active = True
        user.save()
        
        Profile.objects.filter(user=user).update(email_verified=True)
        
        return render(request, 'email_verified.html')
    else:
        return render(request, 'email_invalid.html')

# Custom password reset view with a success message
class PasswordResetConfirmViewWithMessage(SuccessMessageMixin, PasswordResetConfirmView):
    success_message = "Your password has been reset successfully. Please log in with your new password."
