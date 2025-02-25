from django import forms
from hiring.models import Sector, Availability, Location, Education

class FilterJobPostingsForm(forms.Form):
    sector = forms.ModelChoiceField(queryset=Sector.objects.all(), required=False)
    availability = forms.ModelMultipleChoiceField(
        queryset=Availability.objects.all(),
        widget=forms.CheckboxSelectMultiple,
        required=False,
    )
    location = forms.ModelChoiceField(queryset=Location.objects.all(), required=False)
    minimum_criteria__level__lte = forms.ModelChoiceField(
        queryset=Education.objects.all(),
        label="Education",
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
