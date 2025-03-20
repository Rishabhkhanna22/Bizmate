from django.contrib.auth.decorators import login_required
from django.shortcuts import render
from hiring.forms import EmployerSignUpForm, JobseekerSignUpForm
from hiring.helpers import _signup, redirect_if_user_logged_in
from django.contrib.auth.models import User
from django.contrib.auth.tokens import default_token_generator
from django.utils.http import urlsafe_base64_decode
from django.utils.encoding import force_str
from hiring.models import Profile


@redirect_if_user_logged_in
def landing(request):
    return render(request, 'landing.html')


@redirect_if_user_logged_in
def account_type(request):
    return render(request, 'account_type.html')


@redirect_if_user_logged_in
def employer_signup(request):
    return _signup(request, EmployerSignUpForm, 'employer_signup.html')


@redirect_if_user_logged_in
def jobseeker_signup(request):
    return _signup(request, JobseekerSignUpForm, 'jobseeker_signup.html')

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