from django.shortcuts import redirect, reverse
from django.views.generic.detail import DetailView
from hiring.helpers import UserIsAuthenticatedMixin
from hiring.helpers import UserIsAuthenticatedMixin
from django.shortcuts import render
from hiring.helpers import recommend_jobseekers

def home(request):
    context = {}
    jobseeker_recommendations = recommend_jobseekers(request.user)
    context['recommended_jobseekers'] = jobseeker_recommendations
    return render(request, 'home.html', context)
