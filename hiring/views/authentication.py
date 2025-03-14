from django.contrib.auth.decorators import login_required
from django.shortcuts import render
from hiring.forms import EmployerSignUpForm, JobseekerSignUpForm
from hiring.helpers import _signup, redirect_if_user_logged_in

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