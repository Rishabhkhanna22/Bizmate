from re import split
from django import forms
from django.contrib.auth.models import User
from django.db.models import Q
from hiring.models import Employer, Jobseeker, JobPosting, Sector, Availability, Location, Education, Application, Company

# Abstract user sign-up form
class UserSignUpForm(forms.Form):
    username = forms.CharField(max_length=100)
    password = forms.CharField(max_length=100, widget=forms.PasswordInput)

    fullname = forms.CharField(max_length=100)

    # Split full name into first name and last name
    def _split_fullname(self, fullname):
        first_name, _, last_name = fullname.partition(' ')
        return first_name, last_name

    def save(self):
        user = User.objects.create_user(username=self.cleaned_data['username'], password=self.cleaned_data['password'])
        return user

# Employer sign-up form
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
        user.first_name, user.last_name = self._split_fullname(fullname)
        company_name = self.cleaned_data['company_name'].strip()
        company, created = Company.objects.get_or_create(name=company_name)
        employer = Employer(user=user, company_name=company_name)
        if commit:
            user.save()
            employer.save()
        return employer

# Jobseeker sign-up form
class JobseekerSignUpForm(UserSignUpForm, forms.ModelForm):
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
        fields = ['education', 'sector', 'availability', 'location', 'skills', 'experience', 'profile_picture', 'cv_file']


class SearchJobseekerForm(forms.Form):
    skills = forms.CharField(
        label="Skills",
        required=False,
        widget=forms.TextInput(attrs={"class": "form-control", "placeholder": "E.g., Python, Java, Django"})
    )

    experience = forms.CharField(
        label="Experience",
        required=False,
        widget=forms.TextInput(attrs={"class": "form-control", "placeholder": "E.g. NotApple"})
    )

    availability = forms.ModelChoiceField(
        queryset=Availability.objects.all(),
        label="Availability",
        required=False
    )

    location = forms.ModelChoiceField(
        queryset=Location.objects.all(),
        label="Location",
        required=False,
    )

    sort_by = forms.ChoiceField(
        label="Sort By",
        choices=[
            ("name", "Name (A-Z)"),
            ("availability", "Availability"),
        ],
        required=False,
        widget=forms.Select(attrs={"class": "form-control"})
    )

class CreateJobForm(forms.ModelForm):

    company = forms.CharField(max_length=100)

    class Meta:
        model = JobPosting
        fields = [
            'title',
            'company',
            'description',
            'salary',
            'sector',
            'availabilities',
            'location',
            'minimum_criteria',
            'desired_criteria',
        ]
        widgets = {
            'availabilities': forms.CheckboxSelectMultiple,
        }

    def clean_company(self):
        company = self.cleaned_data.get('company', '').strip()
        if not company:
            raise forms.ValidationError("Company name cannot be empty.")
        return company

    def clean(self):
        minimum_criteria = self.cleaned_data.get("minimum_criteria")
        desired_criteria = self.cleaned_data.get("desired_criteria")
        if minimum_criteria is not None and desired_criteria is not None:
            if minimum_criteria.level > desired_criteria.level:
                self.add_error("minimum_criteria", "Cannot be higher than desired criteria.")
                self.add_error("desired_criteria", "Cannot be lower than minimum criteria.")

    def save(self, commit=True):
        jobposting = super().save(commit=False)
        company = self.cleaned_data.get('company')
        company, created = Company.objects.get_or_create(name=company)
        jobposting.company = company

        if commit:
            jobposting.save()
            self.save_m2m()

        return jobposting

        #TODO: May need to add validation for correct model instances in many to many relations
        #when an invalid model instance is chosen simultaneously with a valid one. Realistically
        #shouldn't happen


class FilterJobPostingsForm(forms.Form):
    """Form for filtering and sorting job postings in JobPostingsView."""

    sector = forms.ModelChoiceField(queryset=Sector.objects.all(), empty_label="Any", required=False)
    availabilities__in = forms.ModelMultipleChoiceField(
        queryset=Availability.objects.all(),
        widget=forms.CheckboxSelectMultiple(attrs={"class": "form-check-input"}),
        label="Availability",
        required=False,
    )
    location = forms.ModelChoiceField(queryset=Location.objects.all(), empty_label="Any", required=False)
    minimum_criteria__level__gte = forms.ModelChoiceField(
        queryset=Education.objects.all(),
        label="Min Qualification",
        empty_label="-",
        required=False,
    )
    salary__gte = forms.IntegerField(min_value=0, step_size=1000, label="Min Salary", required=False)
    salary__lte = forms.IntegerField(min_value=0, step_size=1000, label="Max Salary", required=False)
    sort = forms.ChoiceField(
        label="Sort By",
        choices=(
            ("-created_at", "Newest First"),
            ("created_at", "Oldest First"),
            ("-salary", "Salary (High to Low)"),
            ("salary", "Salary (Low to High)"),
        ),
        required=False,
    )

    def clean(self):
        super().clean()
        # Remove sort
        self.cleaned_data.pop("sort")
        # Remove availabilities if empty
        if (av := self.cleaned_data.get("availabilities__in")) is not None and not av.exists():
            self.cleaned_data.pop("availabilities__in")
        # Remove filters with empty values (recheck this if adding CharField to this form)
        self.cleaned_data = {k: v for k, v in self.cleaned_data.items() if v is not None}
        # Show form error if min salary > max salary
        if (mins := self.cleaned_data.get("salary__gte")) is not None and (maxs := self.cleaned_data.get("salary__lte")) is not None and mins > maxs:
            self.add_error("salary__gte", "Must be less than or equal to Max Salary")
            self.add_error("salary__lte", "Must be greater than or equal to Min Salary")
        # Convert from Education object to level (integer)
        if education := self.cleaned_data.get("minimum_criteria__level__gte"):
            self.cleaned_data["minimum_criteria__level__gte"] = education.level


class ApplicationForm(forms.ModelForm):
    class Meta:
        model = Application
        fields = ['jobseeker', 'job_posting']
        widgets = {
            'jobseeker': forms.HiddenInput(),
            'job_posting': forms.HiddenInput(),
        }
