from django import forms
from hiring.models import JobPosting, Application, Company

class CreateJobForm(forms.ModelForm):
    """Form for creating a job posting."""

    class Meta:
        model = JobPosting
        fields = [
            'title',
            'description',
            'salary',
            'sector',
            'availabilities',
            'location',
            'minimum_criteria',
            'desired_criteria',
        ]
        widgets = {
            'availabilities': forms.CheckboxSelectMultiple(attrs={"class": "form-check-input"}),
        }

    def clean(self):
        """Check if minimum criteria is lower than desired criteria."""
        minimum_criteria = self.cleaned_data.get("minimum_criteria")
        desired_criteria = self.cleaned_data.get("desired_criteria")
        if minimum_criteria is not None and desired_criteria is not None:
            if minimum_criteria.level > desired_criteria.level:
                self.add_error("minimum_criteria", "Cannot be higher than desired criteria.")
                self.add_error("desired_criteria", "Cannot be lower than minimum criteria.")

    def save(self, commit=True):
        jobposting = super().save(commit=False)
        if commit:
            jobposting.save()
            self.save_m2m()
        return jobposting


class ApplicationForm(forms.ModelForm):
    """Form for creating an application."""
    
    class Meta:
        model = Application
        fields = ['jobseeker', 'job_posting']
        widgets = {
            'jobseeker': forms.HiddenInput(),
            'job_posting': forms.HiddenInput(),
        }
