from django import forms
from hiring.models import JobPosting, Application, Company


class CreateJobForm(forms.ModelForm):
    str_company = forms.CharField(max_length=100, widget=forms.HiddenInput())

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

    def __init__(self, *args, **kwargs):
        employer = kwargs.pop('employer')
        super().__init__(*args, **kwargs)
        if employer:
            self.fields['str_company'].initial = employer.company_name.name

    def clean_str_company(self):
        company_name = self.cleaned_data.get('str_company', '').strip()
        if not company_name:
            raise forms.ValidationError("Company name cannot be empty.")
        elif not Company.objects.filter(name=company_name).exists():
            raise forms.ValidationError("Company does not exist.")
        return company_name

    def clean(self):
        minimum_criteria = self.cleaned_data.get("minimum_criteria")
        desired_criteria = self.cleaned_data.get("desired_criteria")
        if minimum_criteria is not None and desired_criteria is not None:
            if minimum_criteria.level > desired_criteria.level:
                self.add_error("minimum_criteria", "Cannot be higher than desired criteria.")
                self.add_error("desired_criteria", "Cannot be lower than minimum criteria.")

    def save(self, commit=True):
        jobposting = super().save(commit=False)
        company_name = self.cleaned_data['str_company'].strip()
        company = Company.objects.get(name=company_name)
        jobposting.company = company

        if commit:
            jobposting.save()
            self.save_m2m()

        return jobposting


class ApplicationForm(forms.ModelForm):
    class Meta:
        model = Application
        fields = ['jobseeker', 'job_post']
        widgets = {
            'jobseeker': forms.HiddenInput(),
            'job_post': forms.HiddenInput(),
        }
