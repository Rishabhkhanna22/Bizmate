from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.shortcuts import redirect, get_object_or_404
from django.urls import reverse
from django.views.generic.base import View
from django.views.generic.detail import DetailView
from django.views.generic.list import ListView

from hiring.models import Employer, Company
from hiring.helpers import redirect_if_user_not_employer, UserIsAuthenticatedMixin, UserIsEmployerMixin, UserIsNotEmployerMixin


"""Public view for listing companies"""
class CompanyListView(UserIsNotEmployerMixin, ListView):
    model = Company
    paginate_by = 25
    ordering = "name"

    def get_queryset(self):
        # Filter companies by name if query is provided
        if query := self.request.GET.get("query"):
            return super().get_queryset().filter(name__icontains=query)
        return super().get_queryset()

"""Authenticated users can view company details"""
class CompanyDetailView(UserIsAuthenticatedMixin, DetailView):
    model = Company

"""List all employers in the company"""
class EmployerListView(ListView):
    model = Employer
    paginate_by = 25
    ordering = ["company_name__name", "user__first_name"]

    def get_queryset(self):
        queryset = super().get_queryset()

        # If the logged-in user is an employer, only show employers from their company
        if hasattr(self.request.user, "employer"):
            user_company = self.request.user.employer.company_name
            queryset = queryset.filter(company_name=user_company)

        # Apply search filter 
        if query := self.request.GET.get("query"):
            queryset = queryset.filter(
                Q(user__first_name__icontains=query) |
                Q(user__last_name__icontains=query) |
                Q(company_name__name__icontains=query)
            )

        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["form"] = True
        context["is_manager"] = hasattr(self.request.user, "employer")
        return context

"""View to see employer profile details"""
class EmployerDetailView(UserIsNotEmployerMixin, DetailView):
    model = Employer

"""View to remove an employer"""
class RemoveEmployerView(UserIsEmployerMixin, View):
    def post(self, request, employer_id):
        # Only a manager can remove another employer
        if not self.request.user.employer.is_manager:
            messages.error(request, "You are not authorized to remove employers.")
            return redirect(reverse("employer_list"))
        employer_to_remove = get_object_or_404(Employer, id=employer_id, company_name=self.request.user.employer.company_name)
        # Managers cannot remove other managers
        if employer_to_remove.is_manager:
            messages.error(request, "You cannot remove a manager.")
        else:
            employer_to_remove.user.delete()
            messages.success(request, f"Employer {employer_to_remove.user.first_name} {employer_to_remove.user.last_name} has been removed.")
        return redirect(reverse("employer_list"))
