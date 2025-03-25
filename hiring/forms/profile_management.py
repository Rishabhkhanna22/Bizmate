from django import forms
from hiring.models import Employer, Jobseeker
from django.contrib.auth.models import User

class EmployerProfileForm(forms.ModelForm):
    first_name = forms.CharField(required=True)
    last_name = forms.CharField(required=True)
    email = forms.EmailField(required=True)

    class Meta:
        model = Employer
        fields = ['first_name', 'last_name', 'email', 'about', 'profile_picture']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance and hasattr(self.instance, 'user') and self.instance.user:
            self.fields['first_name'].initial = self.instance.user.first_name
            self.fields['last_name'].initial = self.instance.user.last_name
            self.fields['email'].initial = self.instance.user.email

    def clean(self):
        super().clean()
        if "email" in self.cleaned_data:
            email = self.cleaned_data["email"]
            if email != self.instance.user.email and User.objects.filter(email=email).exists():
                self.add_error("email", "This email is already in use")

    def save(self, commit=True):
        employer = super().save(commit=False)
        if commit:
            employer.user.first_name = self.cleaned_data["first_name"]
            employer.user.last_name = self.cleaned_data["last_name"]
            employer.user.email = self.cleaned_data["email"]
            employer.save()
        return employer

class JobseekerProfileForm(forms.ModelForm):
    first_name = forms.CharField(required=True)
    last_name = forms.CharField(required=True)
    email = forms.EmailField(required=True)

    profile_picture = forms.ImageField(required=False)
    cv_file = forms.FileField(required=False, label="CV File", widget=forms.FileInput(attrs={"accept": "application/pdf"}))

    class Meta:
        model = Jobseeker
        fields = [
            'first_name', 'last_name', 'email',
            'profile_picture', 'sector', 'availability', 'location',
            'highest_education_achieved', 'highschool_name', 'highschool_start_date', 'highschool_end_date', 'highschool_grades',
            'university_degree', 'university_name', 'university_start_date', 'university_end_date', 'university_grade',
            'experience', 'skills', 'aditional_information', 'profile_picture', 'cv_file'
        ]
        widgets = {
            'highschool_start_date': forms.DateInput(attrs={'type': 'date'}),
            'highschool_end_date': forms.DateInput(attrs={'type': 'date'}),
            'university_start_date': forms.DateInput(attrs={'type': 'date'}),
            'university_end_date': forms.DateInput(attrs={'type': 'date'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance and hasattr(self.instance, 'user') and self.instance.user:
            self.fields['first_name'].initial = self.instance.user.first_name
            self.fields['last_name'].initial = self.instance.user.last_name
            self.fields['email'].initial = self.instance.user.email

    def clean(self):
        super().clean()
        if "email" in self.cleaned_data:
            email = self.cleaned_data["email"]
            if email != self.instance.user.email and User.objects.filter(email=email).exists():
                self.add_error("email", "This email is already in use")

    def save(self, commit=True):
        jobseeker = super().save(commit=False)
        if commit:
            jobseeker.user.first_name = self.cleaned_data["first_name"]
            jobseeker.user.last_name = self.cleaned_data["last_name"]
            jobseeker.user.email = self.cleaned_data["email"]
            jobseeker.save()
            if "cv_file" in self.cleaned_data:
                jobseeker.parse_cv()
        return jobseeker
            
        




