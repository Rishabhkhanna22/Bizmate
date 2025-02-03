from django import forms
from django.contrib.auth.models import User
from .models import Employer, Jobseeker, CV

# Abstract user sign-up form
class UserSignUpForm(forms.Form):
    username = forms.CharField(max_length=100)
    password = forms.CharField(max_length=100, widget=forms.PasswordInput)

    def save_user(self):
        return  User.objects.create_user(username=self.cleaned_data['username'], password=self.cleaned_data['password'])

# Employer sign-up form
class EmployerSignUpForm(UserSignUpForm, forms.ModelForm):
    class Meta:
        model = Employer
        fields = ['company_name']

    def save(self, commit=True):
        user = self.save_user()
        employer = Employer(user=user, company_name=self.cleaned_data['company_name'])
        if commit: employer.save()
        return employer

# Jobseeker sign-up form
class JobseekerSignUpForm(UserSignUpForm, forms.ModelForm):
    fullname = forms.CharField(max_length=100)

    class Meta:
        model = Jobseeker
        fields = ['fullname']

    def split_fullname(self, fullname):
        return fullname.split(' ', 1) if ' ' in fullname else (fullname, '')

    def save(self, commit=True):
        user = self.save_user()
        fullname = self.cleaned_data['fullname']
        first_name, last_name = self.split_fullname(fullname)
        jobseeker = Jobseeker(user=user, first_name=first_name, last_name=last_name)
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
        fields = ['first_name', 'last_name', 'education', 'skills', 'experience', 'profile_picture']

# CV editing form
class CVForm(forms.ModelForm):
    class Meta:
        model = CV
        fields = ['file']