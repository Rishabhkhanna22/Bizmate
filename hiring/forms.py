from re import split
from django import forms
from django.contrib.auth.models import User
from django.db.models import Q

from hiring.models import Employer, Jobseeker, JobPosting, Sector, Availabilities, Location, Education,  InterviewSlot


# Abstract user sign-up form
class UserSignUpForm(forms.Form):
    username = forms.CharField(max_length=100)
    password = forms.CharField(max_length=100, widget=forms.PasswordInput)
    email = forms.EmailField(max_length=300, required=True)

    def save(self):
        user = User.objects.create_user(username=self.cleaned_data['username'],
        password=self.cleaned_data['password'],
        email=self.cleaned_data['email'])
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
        fields = ['education', 'sector', 'availabilities', 'location', 'skills', 'experience', 'profile_picture', 'cv_file']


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

    experience = forms.CharField(
        label="Experience",
        required=False,
        widget=forms.TextInput(attrs={"class": "form-control", "placeholder": "E.g. NotApple"})
    )

    availabilities = forms.ModelChoiceField(
        queryset=Availabilities.objects.all(),
        label="Availabilities",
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
            ("availabilities", "Availabilities"),
        ],
        required=False,
        widget=forms.Select(attrs={"class": "form-control"})
    )

    def filter_jobseekers(self):
        jobseekers = Jobseeker.objects.all()

        if not self.is_valid():
            return jobseekers  # Return unfiltered if form is invalid

        query = self.cleaned_data.get("q", "").strip()
        skills = self.cleaned_data.get("skills", "").strip()
        experience = self.cleaned_data.get("experience")
        availabilities = self.cleaned_data.get("availabilities")
        location = self.cleaned_data.get("location")
        sort_by = self.cleaned_data.get("sort_by")

        if query:
            if " " in query:
                first_name, last_name = query.split(" ", 1)
                jobseekers = jobseekers.filter(user__first_name__iexact=first_name, user__last_name__iexact=last_name)
            else:
                jobseekers = jobseekers.filter(
                    Q(user__first_name__icontains=query) |
                    Q(user__last_name__icontains=query) |
                    Q(user__username__icontains=query)
                )

        if skills:
            skill_list = [skill.strip().lower() for skill in skills.split(",")]
            for skill in skill_list:
                jobseekers = jobseekers.filter(skills__icontains=skill)

        if experience:
            experience_list = [exper.strip().lower() for exper in experience.split(",")]
            for experience in experience_list:
                jobseekers = jobseekers.filter(experience__icontains=experience)

        if availabilities:
            jobseekers = jobseekers.filter(availabilities=availabilities)

        if location:
            jobseekers = jobseekers.filter(location=location)

        if sort_by == "availabilities":
            jobseekers = jobseekers.order_by("-availabilities")
        elif sort_by == "name":
            jobseekers = jobseekers.order_by("user__first_name", "user__last_name")

        return jobseekers


class CreateJobForm(forms.ModelForm):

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
            'availabilities': forms.Select,
        }

        #TODO: May need to add validation for correct model instances in many to many relations
        #when an invalid model instance is chosen simultaneously with a valid one. Realistically
        #shouldn't happen


class FilterJobPostingsForm(forms.Form):
    """Form for filtering and sorting job postings in JobPostingsView."""

    sector = forms.ModelChoiceField(queryset=Sector.objects.all(), required=False)
    availabilities = forms.ModelMultipleChoiceField(
        queryset=Availabilities.objects.all(),
        widget=forms.CheckboxSelectMultiple,
        required=False,
    )
    location = forms.ModelChoiceField(queryset=Location.objects.all(), required=False)
    minimum_criteria__level__lte = forms.ModelChoiceField(
        queryset=Education.objects.all(),
        label="Education",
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
        # Convert minimum_criteria__level__lte from Education object to level (integer)
        if education := self.cleaned_data.get("minimum_criteria__level__lte"):
            self.cleaned_data["minimum_criteria__level__lte"] = education.level

class InterviewForm(forms.Form):
    slot_id = forms.ModelChoiceField(queryset=InterviewSlot.objects.filter(available=True), empty_label="Select a slot")
