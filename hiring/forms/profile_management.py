from django import forms
from hiring.models import Employer, Jobseeker

class EmployerProfileForm(forms.ModelForm):
    username = forms.CharField(max_length=30, required=False)

    class Meta:
        model = Employer
        fields = ['about', 'profile_picture', 'company_name']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance and hasattr(self.instance, 'user') and self.instance.user:
            self.fields['username'].initial = self.instance.user.username

class JobseekerProfileForm(forms.ModelForm):
    first_name = forms.CharField(max_length=30, required=False)
    last_name = forms.CharField(max_length=30, required=False)
    username = forms.CharField(max_length=30, required=False)
    profile_picture = forms.ImageField(required=False)
    cv_file = forms.FileField(required=False, label="CV File", widget=forms.FileInput(attrs={"accept": "application/pdf"}))

    class Meta:
        model = Jobseeker
        fields = ['sector', 'availability', 'education', 'location', 'skills', 'experience', 'profile_picture', 'cv_file']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance and hasattr(self.instance, 'user') and self.instance.user:
            self.fields['first_name'].initial = self.instance.user.first_name
            self.fields['last_name'].initial = self.instance.user.last_name
            self.fields['username'].initial = self.instance.user.username
