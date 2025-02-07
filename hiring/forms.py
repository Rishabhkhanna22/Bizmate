from re import split
from django import forms
from django.contrib.auth.models import User
from .models import Employer, Jobseeker

# Abstract user sign-up form
class UserSignUpForm(forms.Form):
    username = forms.CharField(max_length=100)
    password = forms.CharField(max_length=100, widget=forms.PasswordInput)

    def save(self):
        user = User.objects.create_user(username=self.cleaned_data['username'], password=self.cleaned_data['password'])
        return user

# Employer sign-up form
class EmployerSignUpForm(UserSignUpForm, forms.ModelForm):
    class Meta:
        model = Employer
        fields = ['company_name']

    def save(self, commit=True):
        user = super().save()
        employer = Employer(user=user, company_name=self.cleaned_data['company_name'])
        if commit: employer.save()
        return employer

# Jobseeker sign-up form
class JobseekerSignUpForm(UserSignUpForm, forms.ModelForm):
    fullname = forms.CharField(max_length=100)

    class Meta:
        model = Jobseeker
        fields = []

    def save(self, commit=True):
        user = super().save()
        fullname = self.cleaned_data['fullname'].strip()
        user.first_name, user.last_name = self._split_fullname(fullname)
        jobseeker = Jobseeker(user=user)
        if commit: jobseeker.save()
        return jobseeker

#Employer account management form
class EmployerProfileForm(forms.ModelForm):
    profile_picture = forms.ImageField(required=False)

    class Meta:
        model = Employer
        fields = ['company_name', 'about', 'profile_picture'] 

#Jobseeker account management form
class JobseekerProfileForm(forms.ModelForm):
    profile_picture = forms.ImageField(required=False)

    class Meta:
        model = Jobseeker
        fields = ['first_name', 'last_name', 'education', 'skills', 'experience', 'profile_picture', 'cv_file']
    
    # Split full name into first name and last name
    def _split_fullname(self, fullname):
        first_name, _, last_name = fullname.partition(' ')
        return first_name, last_name
