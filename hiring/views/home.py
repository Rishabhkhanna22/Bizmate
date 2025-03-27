from django.shortcuts import redirect, reverse
from django.views.generic.detail import DetailView
from hiring.helpers import UserIsAuthenticatedMixin
from hiring.helpers import UserIsAuthenticatedMixin
from django.shortcuts import render
from hiring.helpers import recommend_jobseekers, recommend_jobs, recommend_employers, redirect_if_user_is_admin
from django.contrib.auth.decorators import login_required

"""Home view for logged-in users, dynamically renders content based on user type"""
@login_required
@redirect_if_user_is_admin
def home(request):
    context = {}
    if hasattr(request.user, 'employer'):
        context['recommended_jobseekers'] = recommend_jobseekers(request.user)
    if hasattr(request.user, 'jobseeker'):
        context['recommended_jobs'] = recommend_jobs(request.user.jobseeker)
        context['recommended_employers'] = recommend_employers(request.user.jobseeker)
    return render(request, 'home.html', context)
