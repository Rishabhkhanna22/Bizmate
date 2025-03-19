from django.contrib.auth.decorators import login_required
from django.shortcuts import render
from hiring.forms import EmployerSignUpForm, JobseekerSignUpForm, CompanySignUpForm
from hiring.helpers import _signup, redirect_if_user_logged_in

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