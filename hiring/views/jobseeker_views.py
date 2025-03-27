from django.db.models import Q, Value as V
from django.db.models.functions import Concat
from django.shortcuts import redirect, get_object_or_404
from django.views.generic.base import View
from django.views.generic.detail import DetailView
from django.views.generic.list import ListView
from django.urls import reverse

from hiring.forms import SearchJobseekerForm
from hiring.models import Jobseeker
from hiring.helpers import UserIsNotJobseekerMixin, UserIsEmployerMixin

"""View to search for jobseekers"""
class SearchJobseekerView(UserIsNotJobseekerMixin, ListView):
    model = Jobseeker
    context_object_name = "jobseekers"
    paginate_by = 25
    
    # Sorting options
    def get_ordering(self):
        if self.request.GET.get("sort_by") == "name":
            return ("user__first_name", "user__last_name")
        else:
            return ("-availability",)
    
    # Custom queryset to handle search filters and keyword-based search
    def get_queryset(self):
        queryset = super().get_queryset()
        if query := self.request.GET.get("query", "").strip():
            queryset = queryset.annotate(full_name=Concat('user__first_name', V(' '), 'user__last_name')).filter(
                Q(full_name__icontains=query) |
                Q(user__username__icontains=query)
            )
        if skills := self.request.GET.get('skills'):
            skill_list = [skill.strip().lower() for skill in skills.split(",")]
            for skill in skill_list:
                queryset = queryset.filter(skills__icontains=skill)
        if experience := self.request.GET.get('experience'):
            experience_list = [exper.strip().lower() for exper in experience.split(",")]
            for experience in experience_list:
                queryset = queryset.filter(experience__icontains=experience)
        filters = {k: v for k, v in self.request.GET.items() if v and k not in ["query", "sort_by", "skills", "experience", "page"]}
        queryset = queryset.filter(**filters)

        if not self.request.user.is_staff:
            queryset = queryset.filter(user__is_active=True)

        return queryset.distinct()
    
    # Add form and saved jobseeker info to context
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["form"] = SearchJobseekerForm(self.request.GET)
        context["is_admin"] = self.request.user.is_staff
        context["saved_jobseeker_ids"] = []
        if hasattr(self.request.user, "employer"):
            context["saved_jobseeker_ids"] = list(self.request.user.employer.saved_jobseekers.values_list("id", flat=True))
        return context

"""View to save a jobseeker for employer"""
class SaveJobseekerView(UserIsEmployerMixin, View):
    def post(self, request, jobseeker_id):
        jobseeker = get_object_or_404(Jobseeker, id=jobseeker_id)
        request.user.employer.saved_jobseekers.add(jobseeker)
        return redirect(reverse("search_jobseeker"))

"""View to unsave a jobseeker for employer"""
class UnsaveJobseekerView(UserIsEmployerMixin, View):
    def post(self, request, jobseeker_id):
        jobseeker = get_object_or_404(Jobseeker, id=jobseeker_id)
        request.user.employer.saved_jobseekers.remove(jobseeker)
        return redirect(reverse("saved_jobseekers"))

"""View to list only saved jobseekers """
class SavedJobseekerListView(SearchJobseekerView):
    template_name = "saved_jobseekers.html"

    def get_queryset(self):
        return super().get_queryset().filter(saved_by_employers=self.request.user.employer)

"""View to show details of jobseeker profile page"""
class JobseekerDetailView(UserIsNotJobseekerMixin, DetailView):
    model = Jobseeker

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        if hasattr(self.request.user, "employer"):
            context["saved_jobseeker_ids"] = list(self.request.user.employer.saved_jobseekers.values_list("id", flat=True))
        return context
