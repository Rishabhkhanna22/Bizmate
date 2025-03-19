from django.contrib.auth.mixins import LoginRequiredMixin
from django.views.generic.detail import DetailView
from django.views.generic.list import ListView
from django.shortcuts import reverse, redirect, get_object_or_404

from hiring.models import Company
from hiring.helpers import UserIsJobseekerMixin


class CompanyListView(UserIsJobseekerMixin, ListView):
    model = Company
    paginate_by = 25
    ordering = "name"

    def get_queryset(self):
        if query := self.request.GET.get("query"):
            return super().get_queryset().filter(name__icontains=query)
        return super().get_queryset()


class CompanyDetailView(LoginRequiredMixin, DetailView):
    model = Company
