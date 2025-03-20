from django import forms
from hiring.models import Employer, Jobseeker
from django.contrib.auth.models import User

class EmployerProfileForm(forms.ModelForm):
    profile_picture = forms.ImageField(required=False)

    class Meta:
        model = Employer
        fields = ['about', 'profile_picture']


class JobseekerProfileForm(forms.ModelForm):
    first_name = forms.CharField(required=True)
    last_name = forms.CharField(required=True)
    email = forms.CharField(required=True)
    phone_number = forms.CharField(required=True)
    profile_picture = forms.ImageField(required=False)
    cv_file = forms.FileField(required=False, label="CV File", widget=forms.FileInput(attrs={"accept": "application/pdf"}))

    class Meta:
        model = Jobseeker
        fields = [
            'first_name', 'last_name', 'email', 'phone_number',
            'profile_picture', 'sector', 'availability', 'location',
            'education_level', 'highschool_name', 'highschool_start_date', 'highschool_end_date', 'highschool_grades',
            'university_name', 'university_start_date', 'university_end_date', 'university_grade',
            'previous_company', 'previous_company_address', 'previous_job_start_date', 'previous_job_end_date',
            'skills', 'aditional_information', 'profile_picture', 'cv_file'
        ]
        widgets = {
            'highschool_start_date': forms.DateInput(attrs={'type': 'date'}),
            'highschool_end_date': forms.DateInput(attrs={'type': 'date'}),
            'university_start_date': forms.DateInput(attrs={'type': 'date'}),
            'university_end_date': forms.DateInput(attrs={'type': 'date'}),
            'previous_job_start_date': forms.DateInput(attrs={'type': 'date'}),
            'previous_job_end_date': forms.DateInput(attrs={'type': 'date'}),
        }
