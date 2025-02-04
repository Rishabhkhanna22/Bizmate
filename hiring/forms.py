from django import forms
from django.contrib.auth.models import User
from .models import Employer, Jobseeker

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

class SearchJobseekerForm(forms.Form):
    q = forms.CharField(
        label="Search by Name",
        required=False,
        widget=forms.TextInput(attrs={"class": "form-control", "placeholder": "Enter jobseeker's name..."})
    )

    skills = forms.CharField(
        label="Skills",
        required=False,
        widget=forms.TextInput(attrs={"class": "form-control", "placeholder": "E.g., Python, Java, Django"})
    )

    experience_level = forms.ChoiceField(
        label="Experience Level",
        choices=[
            ("", "Any"),
            ("junior", "Junior"),
            ("mid", "Mid-level"),
            ("senior", "Senior"),
        ],
        required=False,
        widget=forms.Select(attrs={"class": "form-control"})
    )

    availability = forms.ChoiceField(
        label="Availability",
        choices=[
            ("", "Any"),
            ("full-time", "Full-time"),
            ("part-time", "Part-time"),
            ("freelance", "Freelance"),
        ],
        required=False,
        widget=forms.Select(attrs={"class": "form-control"})
    )

    location = forms.CharField(
        label="Location",
        required=False,
        widget=forms.TextInput(attrs={"class": "form-control", "placeholder": "Enter city or country"})
    )

    sort_by = forms.ChoiceField(
        label="Sort By",
        choices=[
            ("name", "Name (A-Z)"),
            ("experience", "Experience Level"),
        ],
        required=False,
        widget=forms.Select(attrs={"class": "form-control"})
    )
