from django import forms
from hiring.models import JobPosting, Application


class CreateJobForm(forms.ModelForm):
    company = forms.CharField(max_length=100)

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
            'availabilities': forms.CheckboxSelectMultiple(attrs={"class": "form-check-input"}),
        }

    def clean_company(self):
        company = self.cleaned_data.get('company', '').strip()
        if not company:
            raise forms.ValidationError("Company name cannot be empty.")
        return company

    def clean(self):
        minimum_criteria = self.cleaned_data.get("minimum_criteria")
        desired_criteria = self.cleaned_data.get("desired_criteria")
        if minimum_criteria is not None and desired_criteria is not None:
            if minimum_criteria.level > desired_criteria.level:
                self.add_error("minimum_criteria", "Cannot be higher than desired criteria.")
                self.add_error("desired_criteria", "Cannot be lower than minimum criteria.")

    def save(self, commit=True):
        jobposting = super().save(commit=False)
        company = self.cleaned_data.get('company')
        company, created = Company.objects.get_or_create(name=company)
        jobposting.company = company

        if commit:
            jobposting.save()
            self.save_m2m()

        return jobposting


class ApplicationForm(forms.ModelForm):
    class Meta:
        model = Application
        fields = ['jobseeker', 'job_posting']
        widgets = {
            'jobseeker': forms.HiddenInput(),
            'job_posting': forms.HiddenInput(),
        }
