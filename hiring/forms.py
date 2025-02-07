from django import forms
from hiring.models import JobListing

class SignUpForm(forms.Form):
    ROLE_CHOICES = [
        ('jobseeker', 'Jobseeker'),
        ('employer', 'Employer'),
    ]
    username = forms.CharField(max_length=30)
    password = forms.CharField(widget=forms.PasswordInput)
    role = forms.ChoiceField(choices=ROLE_CHOICES)
    name = forms.CharField(max_length=100)

class CreateJobForm(forms.ModelForm):

    class Meta:
        model = JobListing
        fields = [
            'title',
            'company',
            'description',
            'job_types',
            'sector',
            'remote_options',
            'location',
            'postcode',
            'salary_format',
            'salary',
            'start_time',
            'end_time',
            'days_of_week'
        ]
        widgets = {
            'job_types': forms.CheckboxSelectMultiple,
            'remote_options': forms.CheckboxSelectMultiple,
            'days_of_week': forms.CheckboxSelectMultiple
        }

        #TODO: May need to add validation for correct model instances in many to many relations
        #when an invalid model instance is chosen simultaneously with a valid one. Realistically
        #shouldn't happen
