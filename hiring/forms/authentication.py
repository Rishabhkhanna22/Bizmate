from django import forms
from django.contrib.auth.models import User
from hiring.models import Employer, Jobseeker, Company


class UserSignUpForm(forms.Form):
    username = forms.CharField(max_length=100)
    password = forms.CharField(max_length=100, widget=forms.PasswordInput)

    def save(self):
        user = User.objects.create_user(username=self.cleaned_data['username'], password=self.cleaned_data['password'])
        return user

# Employer sign-up form
class EmployerSignUpForm(UserSignUpForm, forms.ModelForm):
    str_company = forms.CharField(max_length=100)
    access_token = forms.CharField(max_length=100, required=False)

    class Meta:
        model = Employer
        fields = ['is_manager', 'company_name']

    def clean_str_company(self):
        company_name = self.cleaned_data.get('str_company', '').strip()
        is_manager = self.cleaned_data.get('is_manager', False)
        if not company_name:
            raise forms.ValidationError("Company name cannot be empty.")
        elif not is_manager and not Company.objects.filter(name=company_name).exists():
            raise forms.ValidationError("Company does not exist.")
        elif is_manager and Company.objects.filter(name=company_name).exists():
            raise forms.ValidationError("Company already exists.")
        return company_name

    def clean_access_token(self):
        token = self.cleaned_data.get('access_token', '')
        is_manager = self.cleaned_data.get('is_manager', False)
        if not is_manager and not token:
            raise forms.ValidationError("Access token cannot be empty.")
        elif not is_manager:
            company_name = self.cleaned_data.get('str_company', '').strip()
            if not Company.objects.filter(name=company_name, access_token=token).exists():
                raise forms.ValidationError("Invalid access token.")
        return token

    def save(self, commit=True):
        user = super().save()
        fullname = self.cleaned_data['fullname'].strip()
        user.first_name, user.last_name = fullname.split(' ', 1)
        company_name = self.cleaned_data['str_company'].strip()
        company, created = Company.objects.get_or_create(name=company_name, defaults={'description': '/'})
        employer = Employer(user=user, company_name=company, about='/')
        if self.cleaned_data['is_manager']:
            employer.is_manager = True
        if commit:
            employer.save()
        return employer

# Jobseeker sign-up form
class JobseekerSignUpForm(UserSignUpForm, forms.ModelForm):
    fullname = forms.CharField(max_length=100)

    class Meta:
        model = Jobseeker
        fields = []

    # Split full name into first name and last name
    def _split_fullname(self, fullname):
        first_name, _, last_name = fullname.partition(' ')
        return first_name, last_name

    def save(self, commit=True):
        user = super().save()
        fullname = self.cleaned_data['fullname'].strip()
        user.first_name, user.last_name = self._split_fullname(fullname)
        user.save()
        jobseeker = Jobseeker(user=user)
        if commit: jobseeker.save()
        return jobseeker
