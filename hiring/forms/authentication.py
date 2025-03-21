from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.password_validation import validate_password
from hiring.models import Employer, Jobseeker, Company


class UserSignUpForm(forms.Form):
    email = forms.EmailField(max_length=100)
    password = forms.CharField(max_length=100, widget=forms.PasswordInput)
    password_confirmation = forms.CharField(max_length=100, widget=forms.PasswordInput)

    def clean_email(self):
        email = self.cleaned_data.get('email')
        if email and User.objects.filter(email=email).exists():
            self.add_error('email', 'Email already exists.')
        return email
    
    def clean_password(self):
        password = self.cleaned_data.get('password')
        try:
            validate_password(password)
        except forms.ValidationError as error:
            self.add_error('password', error)
        return password

    def clean(self):
        cleaned_data = super().clean()
        password = cleaned_data.get('password')
        password_confirmation = cleaned_data.get('password_confirmation')
        if password and password_confirmation and password != password_confirmation:
            self.add_error('password_confirmation', 'Passwords do not match.')
        return cleaned_data

    def save(self, commit=True):
        user = User.objects.create_user(
        username=self.cleaned_data['email'],
        email=self.cleaned_data['email'],
        password=self.cleaned_data['password']
    )
        user.is_active = False
        if commit:
            user.save()
        return user

# Company sign-up form
class CompanySignUpForm(UserSignUpForm, forms.ModelForm):
    str_company = forms.CharField(max_length=100, label="Company Name")
    
    class Meta:
        model = Employer
        fields = []
        
    def clean_str_company(self):
        company_name = self.cleaned_data.get('str_company', '').strip()
        if not company_name:
            raise forms.ValidationError("Company name cannot be empty.")
        if Company.objects.filter(name=company_name).exists():
            raise forms.ValidationError("Company already exists.")
        return company_name
        
    def save(self, commit=True):
        user = super().save()
        company_name = self.cleaned_data['str_company'].strip()
        company = Company.objects.create(name=company_name, description='/')
        employer = Employer(user=user, company_name=company, about='/', is_manager=True)
        if commit: 
            employer.save()
        return employer

# Employer sign-up form
class EmployerSignUpForm(UserSignUpForm, forms.ModelForm):
    email = forms.EmailField(required=True)
    str_company = forms.CharField(max_length=100, label="Company Name")
    access_token = forms.CharField(max_length=100, required=False, label="Company Access Token")

    class Meta:
        model = Employer
        fields = []
        
    def clean_str_company(self):
        company_name = self.cleaned_data.get('str_company', '').strip()
        if not company_name:
            raise forms.ValidationError("Company name cannot be empty.")
        if not Company.objects.filter(name=company_name).exists():
            raise forms.ValidationError("Company does not exist.")
        return company_name
        
    def clean_access_token(self):
        token = self.cleaned_data.get('access_token', '')
        if not token:
            raise forms.ValidationError("Access token cannot be empty.")
        
        company_name = self.cleaned_data.get('str_company', '').strip()
        if company_name and not Company.objects.filter(name=company_name, access_token=token).exists():
            raise forms.ValidationError("Invalid access token for this company.")
        return token
        
    def save(self, commit=True):
        user = super().save()
        fullname = self.cleaned_data['fullname'].strip()
        user.first_name, user.last_name = fullname.split(' ', 1)
        user.email = self.cleaned_data['email']
        company_name = self.cleaned_data['str_company'].strip()
        company = Company.objects.get(name=company_name)
        employer = Employer(user=user, company_name=company, about='/', is_manager=False)
        if commit:
            user.save()
            employer.save()
        return employer

# Jobseeker sign-up form
class JobseekerSignUpForm(UserSignUpForm, forms.ModelForm):
    fullname = forms.CharField(max_length=100)
    email = forms.EmailField(required=True)
    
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
        user.email = self.cleaned_data['email']
        if commit:
            user.save()  
            jobseeker = Jobseeker(user=user)
            jobseeker.save()
        return jobseeker
