from django.views.generic.detail import DetailView
from django.views.generic.list import ListView

from hiring.models import Company
from hiring.helpers import UserIsAuthenticatedMixin, UserIsNotEmployerMixin


class CompanyListView(UserIsNotEmployerMixin, ListView):
    model = Company
    paginate_by = 25
    ordering = "name"

    def get_queryset(self):
        if query := self.request.GET.get("query"):
            return super().get_queryset().filter(name__icontains=query)
        return super().get_queryset()


class CompanyDetailView(UserIsAuthenticatedMixin, DetailView):
    model = Company
