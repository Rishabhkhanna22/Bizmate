from dataclasses import fields
from django import forms
from django.contrib.auth.models import User
from .models import BaseUser, Employer, Jobseeker

# Abstract user sign-up form
class UserSignUpForm(forms.Form):
    # Username field with a maximum length of 100 characters
    username = forms.CharField(max_length=100)
    # Password field with a maximum length of 100 characters
    password = forms.CharField(max_length=100, widget=forms.PasswordInput)

    def save_user(self):
        user = User.objects.create_user(username=self.cleaned_data['username'], password=self.cleaned_data['password'])
        return user

# Employer sign-up form
class EmployerSignUpForm(UserSignUpForm, forms.ModelForm):
    class Meta:
        model = Employer
        fields = ['company_name']

    def save(self, commit=True):
        user = self.save_user()
        employer = Employer(user=user, company_name=self.cleaned_data['company_name'])
        if commit:
            employer.save()
        return employer

# Jobseeker sign-up form
class JobseekerSignUpForm(UserSignUpForm, forms.ModelForm):
    class Meta:
        model = Jobseeker
        fields = ['first_name', 'last_name']

    def save(self, commit=True):
        user = self.save_user()
        jobseeker = Jobseeker(user=user, name=self.cleaned_data['first_name'])
        if commit:
            jobseeker.save()
        return jobseeker
