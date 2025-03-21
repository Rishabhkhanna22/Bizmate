from django import forms
from hiring.models import Employer, Jobseeker
from django.contrib.auth.models import User

class EmployerProfileForm(forms.ModelForm):
    username = forms.CharField(max_length=30, required=False)

    class Meta:
        model = Employer
        fields = ['about', 'profile_picture', 'company_name']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance and hasattr(self.instance, 'user') and self.instance.user:
            self.fields['username'].initial = self.instance.user.username

class JobseekerProfileForm(forms.ModelForm):
    first_name = forms.CharField(required=True)
    last_name = forms.CharField(required=True)
    email = forms.EmailField(required=True)
    phone_number = forms.CharField(required=True)

    profile_picture = forms.ImageField(required=False)
    cv_file = forms.FileField(required=False, label="CV File", widget=forms.FileInput(attrs={"accept": "application/pdf"}))

    class Meta:
        model = Jobseeker
        fields = [
            'first_name', 'last_name', 'email', 'phone_number',
            'profile_picture', 'sector', 'availabilities', 'location',
            'highest_education_achieved', 'highschool_name', 'highschool_start_date', 'highschool_end_date', 'highschool_grades',
            'university_degree', 'university_name', 'university_start_date', 'university_end_date', 'university_grade',
            'experience', 'skills', 'aditional_information', 'profile_picture', 'cv_file'
        ]
        widgets = {
            'highschool_start_date': forms.DateInput(attrs={'type': 'date'}),
            'highschool_end_date': forms.DateInput(attrs={'type': 'date'}),
            'university_start_date': forms.DateInput(attrs={'type': 'date'}),
            'university_end_date': forms.DateInput(attrs={'type': 'date'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance and hasattr(self.instance, 'user') and self.instance.user:
            self.fields['first_name'].initial = self.instance.user.first_name
            self.fields['last_name'].initial = self.instance.user.last_name
            self.fields['username'].initial = self.instance.user.username
