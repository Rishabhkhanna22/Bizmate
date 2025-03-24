from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, get_object_or_404
from django.views.generic.detail import DetailView
from django.views.generic.list import ListView

from hiring.models import Employer, Company
from hiring.helpers import redirect_if_user_not_employer, UserIsAuthenticatedMixin, UserIsNotEmployerMixin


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


class EmployerListView(ListView):
    model = Employer
    paginate_by = 25
    ordering = ["company_name__name", "user__first_name"]

    def get_queryset(self):
        queryset = super().get_queryset()

        if hasattr(self.request.user, "employer"):
            user_company = self.request.user.employer.company_name
            queryset = queryset.filter(company_name=user_company)

        if query := self.request.GET.get("query"):
            queryset = queryset.filter(company_name__name__icontains=query)

        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["form"] = True
        context["is_manager"] = hasattr(self.request.user, "employer")
        return context


@login_required
@redirect_if_user_not_employer
def remove_employer(request, employer_id):
    if not request.user.employer.is_manager:
        messages.error(request, "You are not authorized to remove employers.")
        return redirect("employer_list")

    if request.method == 'POST':
        employer_to_remove = get_object_or_404(Employer, id=employer_id)

        if employer_to_remove.company_name != request.user.employer.company_name:
            messages.error(request, "You can only remove employers from your own company.")
            return redirect("employer_list")

        if employer_to_remove.is_manager:
            messages.error(request, "You cannot remove a manager.")
            return redirect("employer_list")

        employer_to_remove.user.delete()
        messages.success(request, f"Employer {employer_to_remove.user.first_name} {employer_to_remove.user.last_name} has been removed.")
        return redirect('employer_list')

    messages.error(request, "Invalid request.")
    return redirect("employer_list")


class EmployerDetailView(UserIsNotEmployerMixin, DetailView):
    model = Employer
