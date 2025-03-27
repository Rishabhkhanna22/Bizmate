from django import forms
from django.db.models import Q

from hiring.models import Jobseeker, Sector, Availability, Location, Education, Application


class SearchJobseekerForm(forms.Form):
    """Form for filtering and sorting job seekers in SearchJobseekerView."""

    skills = forms.CharField(
        label="Skills",
        required=False,
        widget=forms.TextInput(attrs={"placeholder": "E.g., Python, Java, Django"})
    )
    experience = forms.CharField(
        label="Experience",
        required=False,
        widget=forms.TextInput(attrs={"placeholder": "E.g. NotApple"})
    )
    highest_education_achieved = forms.ModelChoiceField(
        queryset=Education.objects.all(),
        label="highest Education Achieved",
        empty_label="Any",
        required=False
    )
    availability = forms.ModelChoiceField(
        queryset=Availability.objects.all(),
        label="Availability",
        empty_label="Any",
        required=False
    )
    location = forms.ModelChoiceField(
        queryset=Location.objects.all(),
        label="Location",
        empty_label="Any",
        required=False,
    )
    sort_by = forms.ChoiceField(
        label="Sort By",
        choices=[
            ("name", "Name (A-Z)"),
            ("availability", "Availability"),
        ],
        required=False,
    )


class FilterJobPostingsForm(forms.Form):
    """Form for filtering and sorting job postings in JobPostingListView."""

    sector = forms.ModelChoiceField(queryset=Sector.objects.all(), empty_label="Any", required=False)
    availabilities__in = forms.ModelMultipleChoiceField(
        queryset=Availability.objects.all(),
        widget=forms.CheckboxSelectMultiple(attrs={"class": "form-check-input"}),
        label="Availabilities",
        required=False,
    )
    location = forms.ModelChoiceField(queryset=Location.objects.all(), empty_label="Any", required=False)
    minimum_criteria__level__gte = forms.ModelChoiceField(
        queryset=Education.objects.all(),
        label="Min Qualification",
        empty_label="-",
        required=False,
    )
    salary__gte = forms.IntegerField(min_value=0, step_size=1000, label="Min Salary", required=False)
    salary__lte = forms.IntegerField(min_value=0, step_size=1000, label="Max Salary", required=False)
    sort = forms.ChoiceField(
        label="Sort By",
        choices=(
            ("-created_at", "Newest First"),
            ("created_at", "Oldest First"),
            ("-salary", "Salary (High to Low)"),
            ("salary", "Salary (Low to High)"),
        ),
        required=False,
    )
    company_id = forms.IntegerField(widget=forms.HiddenInput, required=False)
    created_by_id = forms.IntegerField(widget=forms.HiddenInput, required=False)

    def clean(self):
        super().clean()
        # Remove sort
        self.cleaned_data.pop("sort")
        # Remove availabilities if empty
        if (av := self.cleaned_data.get("availabilities__in")) is not None and not av.exists():
            self.cleaned_data.pop("availabilities__in")
        # Remove filters with empty values (recheck this if adding CharField to this form)
        self.cleaned_data = {k: v for k, v in self.cleaned_data.items() if v is not None}
        # Show form error if min salary > max salary
        if (mins := self.cleaned_data.get("salary__gte")) is not None and (maxs := self.cleaned_data.get("salary__lte")) is not None and mins > maxs:
            self.add_error("salary__gte", "Must be less than or equal to Max Salary")
            self.add_error("salary__lte", "Must be greater than or equal to Min Salary")
        # Convert from Education object to level (integer)
        if education := self.cleaned_data.get("minimum_criteria__level__gte"):
            self.cleaned_data["minimum_criteria__level__gte"] = education.level


class FilterRatingForm(forms.Form):
    """Form for filtering and sorting ratings in RatingListView."""

    value__gte = forms.IntegerField(min_value=0, max_value=5, step_size=1, label="Min Rating", required=False)
    value__lte = forms.IntegerField(min_value=0, max_value=5, step_size=1, label="Max Rating", required=False)
    sort = forms.ChoiceField(
        label="Sort By",
        choices=(
            ("-created_at", "Newest First"),
            ("created_at", "Oldest First"),
            ("-updated_at", "Newest Updated"),
            ("updated_at", "Oldest Updated"),
            ("-value", "Rating (High to Low)"),
            ("value", "Rating (Low to High)"),
        ),
        required=False,
    )

    def clean(self):
        super().clean()
        # Remove sort
        self.cleaned_data.pop("sort")
        # Remove filters with empty values (recheck this if adding CharField to this form)
        self.cleaned_data = {k: v for k, v in self.cleaned_data.items() if v is not None}
        # Show form error if min rating > max rating
        if (mins := self.cleaned_data.get("value__gte")) is not None and (maxs := self.cleaned_data.get("value__lte")) is not None and mins > maxs:
            self.add_error("value__gte", "Must be less than or equal to Max Rating")
            self.add_error("value__lte", "Must be greater than or equal to Min Rating")


class FilterApplicationsForm(forms.Form):
    """Filter application list for job seekers."""
    status = forms.ChoiceField(choices=[("", "Filter by Status"), *Application.Status.choices], required=False)
    sort = forms.ChoiceField(
        choices=(
            ("-applied_at", "Newest First"),
            ("applied_at", "Oldest First"),
            ("-updated_at", "Last Updated"),
        ),
        required=False
    )
