from django import forms
from django.contrib.auth import authenticate
from django.contrib.auth.models import User
from django.contrib.auth.password_validation import validate_password
from hiring.models import Employer, Jobseeker, Company


class UserSignInForm(forms.Form):
    """Form for user sign-in"""

    email = forms.EmailField(max_length=100, required=True)
    password = forms.CharField(max_length=100, widget=forms.PasswordInput())

    def clean(self):
        """Check if email and password is correct"""
        super().clean()
        email = self.cleaned_data.get("email")
        password = self.cleaned_data.get("password")
        if (user := authenticate(username=email, password=password)) is None:
            raise forms.ValidationError("Email or password incorrect or account is deactivated.")
        self.cleaned_data["user"] = user


class UserSignUpForm(forms.Form):
    """Form for user sign-up"""

    fullname = forms.CharField(label="Full Name", max_length=100)
    email = forms.EmailField(max_length=100, required=True)
    password = forms.CharField(max_length=100, widget=forms.PasswordInput())
    password_confirmation = forms.CharField(max_length=100, widget=forms.PasswordInput())

    def _split_fullname(self, fullname):
        """Split fullname into first and last name"""
        first_name, _, last_name = fullname.partition(' ')
        return first_name, last_name

    def clean_email(self):
        """Check if email already exists"""
        email = self.cleaned_data.get('email')
        if email and User.objects.filter(email=email).exists():
            self.add_error('email', 'Email already exists.')
        return email
    
    def clean_password(self):
        """Check if password is valid"""
        password = self.cleaned_data.get('password')
        try:
            validate_password(password)
        except forms.ValidationError as error:
            self.add_error('password', error)
        return password

    def clean(self):
        """Check if password and password_confirmation match"""
        cleaned_data = super().clean()
        password = cleaned_data.get('password')
        password_confirmation = cleaned_data.get('password_confirmation')
        if password and password_confirmation and password != password_confirmation:
            self.add_error('password_confirmation', 'Passwords do not match.')
        return cleaned_data

    def save(self, commit=True):
        fullname = self.cleaned_data['fullname'].strip()
        first_name, last_name = self._split_fullname(fullname)
        user = User.objects.create_user(
            username=self.cleaned_data['email'],
            email=self.cleaned_data['email'],
            password=self.cleaned_data['password'],
            first_name=first_name,
            last_name=last_name
        )

        user.is_active = False
        if commit:
            user.save()
        return user

class BaseEmployerSignUpForm(UserSignUpForm):
    """Base form for employer sign-up"""

    is_manager = True
    str_company = forms.CharField(max_length=100, label="Company Name")
    
    class Meta:
        model = Employer
        fields = []
        
    def clean_str_company(self):
        """Check if company name is valid"""
        company_name = self.cleaned_data.get('str_company', '').strip()
        if not company_name:
            raise forms.ValidationError("Company name cannot be empty.")
        return company_name

    def save(self, commit=True):
        """Save employer and company"""
        user = super().save(commit)
        company_name = self.cleaned_data['str_company'].strip()
        company = self._get_company(company_name)
        employer = Employer(user=user, company_name=company, about='/', is_manager=self.is_manager)
        if commit:
            company.save()
            employer.save()
        return employer

    def _get_company(self, company_name):
        """Get company object"""
        return Company(name=company_name, description='/')

class CompanySignUpForm(BaseEmployerSignUpForm):
    """Form for company sign-up"""
    
    def clean_str_company(self):
        """Check if company name already exists"""
        company_name = super().clean_str_company()
        if Company.objects.filter(name=company_name).exists():
            raise forms.ValidationError("Company already exists.")
        return company_name

class EmployerSignUpForm(BaseEmployerSignUpForm):
    """Form for employer sign-up"""

    is_manager = False
    access_token = forms.CharField(max_length=100, required=False, label="Company Access Token")

    def clean_str_company(self):
        """Check if company name exists"""
        company_name = super().clean_str_company()
        if not Company.objects.filter(name=company_name).exists():
            raise forms.ValidationError("Company does not exist.")
        return company_name
        
    def clean_access_token(self):
        """Check if access token is valid"""
        token = self.cleaned_data.get('access_token', '')
        if not token:
            raise forms.ValidationError("Access token cannot be empty.")
        
        # Check if access token is valid for the company
        company_name = self.cleaned_data.get('str_company', '').strip()
        if company_name and not Company.objects.filter(name=company_name, access_token=token).exists():
            raise forms.ValidationError("Invalid access token for this company.")
        return token

    def _get_company(self, company_name):
        """Get company object"""
        return Company.objects.get(name=company_name)

class JobseekerSignUpForm(UserSignUpForm):
    """Form for jobseeker sign-up"""
    
    class Meta:
        model = Jobseeker
        fields = []

    def save(self, commit=True):
        user = super().save(commit)
        jobseeker = Jobseeker(user=user)
        if commit:
            jobseeker.save()
        return jobseeker
