from django.shortcuts import redirect, reverse
from django.views.generic.detail import DetailView
from hiring.helpers import UserIsAuthenticatedMixin
from hiring.helpers import UserIsAuthenticatedMixin
from django.shortcuts import render
from hiring.helpers import recommend_jobseekers

def home(request):
    context = {}
    if hasattr(request.user, 'employer'):
        context['recommended_jobseekers'] = recommend_jobseekers(request.user)
    return render(request, 'home.html', context)
