from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect
from hiring.forms import EmployerSignUpForm, JobseekerSignUpForm, CompanySignUpForm
from hiring.helpers import _signup, redirect_if_user_logged_in
from django.contrib.auth.models import User
from django.contrib.auth.tokens import default_token_generator
from django.utils.http import urlsafe_base64_decode
from django.utils.encoding import force_str
from hiring.models import Profile
from django.contrib.auth.views import PasswordResetConfirmView, update_session_auth_hash
from django.contrib.messages.views import SuccessMessageMixin
from django.urls import reverse_lazy
from django.contrib import messages

@redirect_if_user_logged_in
def landing(request):
    return render(request, 'landing.html')

@redirect_if_user_logged_in
def hire(request):
    return render(request, 'hire.html')

@redirect_if_user_logged_in
def register_company(request):
    return _signup(request, CompanySignUpForm, 'register_company.html')

@redirect_if_user_logged_in
def register_employer(request):
    return _signup(request, EmployerSignUpForm, 'register_employer.html')

@redirect_if_user_logged_in
def register_jobseeker(request):
    return _signup(request, JobseekerSignUpForm, 'register_jobseeker.html')

"""def jobseeker_signup(request):
    return _signup(request, JobseekerSignUpForm, 'jobseeker_signup.html')"""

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
    
class PasswordResetConfirmViewwithMessage(SuccessMessageMixin, PasswordResetConfirmView):
    success_url = reverse_lazy('sign_in')  

    def form_valid(self, form):
        user = form.user  
        new_password = form.cleaned_data["new_password1"]
        user.set_password(new_password)  
        user.save()
        update_session_auth_hash(self.request, user)  

        messages.success(self.request, "Your password has been reset successfully. Please log in with your new password.")
        return redirect(self.get_success_url())
