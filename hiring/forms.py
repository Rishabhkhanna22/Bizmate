from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User

class SignUpForm(UserCreationForm):
    ROLE_CHOICES = [
        ('jobseeker', 'Jobseeker'),
        ('employer', 'Employer'),
    ]
    role = forms.ChoiceField(choices=ROLE_CHOICES)
    name = forms.CharField(max_length=100)

    class Meta:
        model = User
        fields = ['username', 'password1', 'password2', 'role', 'name']
        