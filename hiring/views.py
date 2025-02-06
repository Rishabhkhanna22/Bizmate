from django.shortcuts import render, redirect
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from .forms import EmployerSignUpForm, JobseekerSignUpForm

# View for the landing page
def landing(request):
    return render(request, 'landing.html')

# View for the account type selection page
def account_type(request):
    return render(request, 'account_type.html')

# Helper function to validate form data
def validate_form(request, form):
    if form.is_valid():
        user_type = form.save()
        login(request, user_type.user)
        return redirect('dashboard')

# Helper function to handle user signup
def signup(request, form_class, template_name):
    if request.method == 'POST':
        form = form_class(request.POST)
        response =  validate_form(request, form)
        if response: return response
    form = form_class()
    return render(request, template_name, {'form': form})

# View for employer signup page
def employer_signup(request):
    return signup(request, EmployerSignUpForm, 'employer_signup.html')

# View for jobseeker signup page
def jobseeker_signup(request):
    return signup(request, JobseekerSignUpForm, 'jobseeker_signup.html')

# View for the dashboard page
@login_required
def dashboard(request):
    return render(request, 'dashboard.html')
