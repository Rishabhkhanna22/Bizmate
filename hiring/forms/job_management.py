from django import forms
from hiring.models import JobPosting

class CreateJobForm(forms.ModelForm):
    class Meta:
        model = JobPosting
        fields = [
            'title',
            'company',
            'description',
            'salary',
            'sector',
            'availabilities',
            'location',
            'minimum_criteria',
            'desired_criteria',
        ]
        widgets = {
            'availabilities': forms.CheckboxSelectMultiple,
        }
