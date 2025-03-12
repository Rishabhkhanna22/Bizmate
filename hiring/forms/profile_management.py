from django import forms
from hiring.models import Employer, Jobseeker


class EmployerProfileForm(forms.ModelForm):
    profile_picture = forms.ImageField(required=False)

    class Meta:
        model = Employer
        fields = ['company_name', 'about', 'profile_picture']


class JobseekerProfileForm(forms.ModelForm):
    profile_picture = forms.ImageField(required=False)
    cv_file = forms.FileField(required=False, label="CV File", widget=forms.FileInput(attrs={"accept": "application/pdf"}))

    class Meta:
        model = Jobseeker
        fields = ['education', 'sector', 'availability', 'location', 'skills', 'experience', 'profile_picture', 'cv_file']
