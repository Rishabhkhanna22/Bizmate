from django.shortcuts import redirect, reverse
from django.views.generic.detail import DetailView
from hiring.helpers import UserIsAuthenticatedMixin
from hiring.helpers import UserIsAuthenticatedMixin
from django.shortcuts import render

def home(request):
    return render(request, 'home.html')
