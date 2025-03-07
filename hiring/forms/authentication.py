from django import forms
from django.contrib.auth.models import User
from hiring.models import Employer, Jobseeker


class UserSignUpForm(forms.Form):
    username = forms.CharField(max_length=100)
    password = forms.CharField(max_length=100, widget=forms.PasswordInput)
    fullname = forms.CharField(max_length=100)

    def save(self):
        user = User.objects.create_user(username=self.cleaned_data['username'], password=self.cleaned_data['password'])
        return user


class EmployerSignUpForm(UserSignUpForm, forms.ModelForm):
    company_name = forms.CharField(max_length=100)

    class Meta:
        model = Employer
        fields = ['company_name']

    def clean(self):
        company_name = self.cleaned_data.get('company_name', '').strip()
        if not company_name:
            raise forms.ValidationError("Company name cannot be empty.")
        return company_name

    def save(self, commit=True):
        user = super().save(commit=False)
        fullname = self.cleaned_data['fullname'].strip()
        user.first_name, user.last_name = fullname.split(' ', 1)
        company_name = self.cleaned_data['company_name'].strip()
        company, created = Company.objects.get_or_create(name=company_name)
        employer = Employer(user=user, company_name=company_name)
        if commit:
            user.save()
            employer.save()
        return employer


class JobseekerSignUpForm(UserSignUpForm, forms.ModelForm):
    class Meta:
        model = Jobseeker
        fields = []

    def save(self, commit=True):
        user = super().save()
        fullname = self.cleaned_data['fullname'].strip()
        user.first_name, user.last_name = fullname.split(' ', 1)
        jobseeker = Jobseeker(user=user)
        if commit:
            jobseeker.save()
        return jobseeker
