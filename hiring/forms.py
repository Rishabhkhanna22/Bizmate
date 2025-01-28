from django import forms

class SignUpForm(forms.Form):
    ROLE_CHOICES = [
        ('jobseeker', 'Jobseeker'),
        ('employer', 'Employer'),
    ]
    username = forms.CharField(max_length=30)
    password = forms.CharField(widget=forms.PasswordInput)
    role = forms.ChoiceField(choices=ROLE_CHOICES)
    name = forms.CharField(max_length=100)