from django.contrib.auth.models import User
from django.db.models import Q
from django.shortcuts import render, redirect, get_object_or_404
from django.urls import reverse, reverse_lazy
from django.views.generic.detail import DetailView
from django.views.generic.list import ListView
from django.views.generic.edit import FormView, DeleteView
from hiring.forms import RatingForm, FilterRatingForm
from hiring.models import Jobseeker, Employer, Company, Rating
from hiring.helpers import (
    UserIsJobseekerMixin, UserIsEmployerMixin, UserIsNotEmployerMixin, UserIsAuthenticatedMixin,
)

"""View to rate a company"""
class RatingFormView(UserIsJobseekerMixin, FormView):
    template_name = "rating_form.html"
    model = Rating
    form_class = RatingForm

    def setup(self, request, *args, **kwargs):
        super().setup(request, *args, **kwargs)
        if self.test_func():
            self.jobseeker = self.request.user.jobseeker
        self.company = get_object_or_404(Company, pk=self.kwargs['company_id'])

    def form_valid(self, form):
        rating = form.save(commit=False)
        rating.jobseeker = self.jobseeker
        rating.company = self.company
        rating.save()
        return redirect(rating.get_absolute_url())

    def get_context_data(self, **kwargs):
        return {**super().get_context_data(**kwargs), 'company': self.company, 'rating_values': [1, 2, 3, 4, 5]}

    def get_form_kwargs(self):
        form_kwargs = super().get_form_kwargs()
        
        if (Rating.objects.filter(jobseeker=self.jobseeker, company=self.company).exists()):
            form_kwargs['instance'] = Rating.objects.get(jobseeker=self.jobseeker, company=self.company)
        
        return form_kwargs

"""View to shown the detailed ratings of a company"""
class RatingDetailView(UserIsAuthenticatedMixin, DetailView):
    queryset = Rating.objects.all()

"""View to sort and filter all the ratings"""
class RatingListView(UserIsAuthenticatedMixin, ListView):
    model = Rating
    paginate_by = 25

    def get_ordering(self):
        return self.request.GET.get("sort", "-created_at")

    def get_queryset(self):
        queryset = super().get_queryset()
        # Title and description
        if query := self.request.GET.get("query"):
            queryset = queryset.filter(
                Q(company__name__icontains=query)|
                Q(jobseeker__user__first_name__icontains=query)|
                Q(jobseeker__user__last_name__icontains=query))
        # Filters
        if (form := FilterRatingForm(self.request.GET)).is_valid():
            queryset = queryset.filter(**form.cleaned_data)
        else:
            return self.model.objects.none()
        
        return queryset

    def get_context_data(self, **kwargs):
        return {**super().get_context_data(), "form": FilterRatingForm(self.request.GET), "show_jobseeker_name": True}

"""View to show all ratings of a company"""
class CompanyRatingListView(UserIsEmployerMixin, RatingListView):

    def get_queryset(self):
        return super().get_queryset().filter(company=self.request.user.employer.company_name)

    def get_context_data(self, **kwargs):
        return {**super().get_context_data(), "title": f'Ratings for {self.request.user.employer.company_name.name}'}

"""View to list rating of a jobseeker"""
class JobseekerRatingListView(UserIsJobseekerMixin, RatingListView):

    def get_queryset(self):
        return super().get_queryset().filter(jobseeker=self.request.user.jobseeker)

    def get_context_data(self, **kwargs):
        return {**super().get_context_data(), "title": "My Ratings", "show_jobseeker_name": False}

"""View to delete the ratings"""
class DeleteRatingView(UserIsNotEmployerMixin, DeleteView):
    model = Rating
    success_url = reverse_lazy('list_rating')

    def get_queryset(self):
        queryset = super().get_queryset()
        if hasattr(self.request.user, "jobseeker"):
            return queryset.filter(jobseeker=self.request.user.jobseeker)
        else:
            return queryset