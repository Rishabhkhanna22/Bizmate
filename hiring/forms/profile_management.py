from django import forms
from hiring.models import Employer, Jobseeker
from django.contrib.auth.models import User

class BaseProfileForm(forms.ModelForm):
    """Form for creating and updating user profiles"""

    first_name = forms.CharField(required=True)
    last_name = forms.CharField(required=True)
    email = forms.EmailField(required=True)

    def __init__(self, *args, **kwargs):
        """Initializes the form with the user's first name, last name and email"""
        super().__init__(*args, **kwargs)
        # Set the initial values of the first name, last name and email fields
        if self.instance and hasattr(self.instance, 'user') and self.instance.user:
            self.fields['first_name'].initial = self.instance.user.first_name
            self.fields['last_name'].initial = self.instance.user.last_name
            self.fields['email'].initial = self.instance.user.email

    def clean(self):
        """Validates the email field to ensure it is unique"""
        super().clean()
        # Check if the email is unique
        if "email" in self.cleaned_data:
            email = self.cleaned_data["email"]
            if email != self.instance.user.email and User.objects.filter(email=email).exists():
                self.add_error("email", "This email is already in use")

    def save(self, commit=True):
        """Saves the profile and updates the user's first name, last name and email"""
        profile = super().save(commit=False)
        if commit:
            profile.user.first_name = self.cleaned_data["first_name"]
            profile.user.last_name = self.cleaned_data["last_name"]
            profile.user.email = self.cleaned_data["email"]
            profile.save()
        return profile

class EmployerProfileForm(BaseProfileForm):
    """Form for creating and updating employer profiles"""

    comp_name = forms.CharField(max_length=100, label="Company Name", required=True)
    company_description = forms.CharField(max_length=10000, required=True, widget=forms.Textarea)

    class Meta:
        model = Employer
        fields = ['first_name', 'last_name', 'email', 
                'about', 'profile_picture', 'comp_name', 'company_description']

    def __init__(self, *args, **kwargs):
        """Initializes the form with the company name and description"""
        super().__init__(*args, **kwargs)
        # Set the initial values of the company name and description fields
        if self.instance and hasattr(self.instance, 'company_name') and self.instance.company_name:
            self.fields['comp_name'].initial = self.instance.company_name.name
            self.fields['company_description'].initial = self.instance.company_name.description

    def save(self, commit=True):
        """Saves the employer profile and updates the company name and description"""
        employer = super().save(commit)
        if commit:
            employer.company_name.name = self.cleaned_data["comp_name"]
            employer.company_name.description = self.cleaned_data["company_description"]
            employer.company_name.save()
        return employer

class JobseekerProfileForm(BaseProfileForm):
    """Form for creating and updating jobseeker profiles"""

    class Meta:
        model = Jobseeker
        fields = [
            'first_name', 'last_name', 'email',
            'profile_picture', 'sector', 'availability', 'location',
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

    def save(self, commit=True):
        """Saves the jobseeker profile and parses the CV file"""

        jobseeker = super().save(commit)
        # Parse the CV file
        if commit:
            if "cv_file" in self.cleaned_data:
                jobseeker.parse_cv()
        return jobseeker