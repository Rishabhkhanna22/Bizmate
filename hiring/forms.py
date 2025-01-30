from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User

# Custom sign-up form inheriting from the built-in UserCreationForm
class SignUpForm(UserCreationForm):
    # Choices for the role field
    ROLE_CHOICES = [
        ('jobseeker', 'Jobseeker'),
        ('employer', 'Employer'),
    ]
    # Role field with the choices above
    role = forms.ChoiceField(choices=ROLE_CHOICES)
    # Name field with a maximum length of 100 characters
    name = forms.CharField(max_length=100)

    class Meta:
        # Specify the User model
        model = User
        # Fields to include in the form
        fields = ['username', 'password1', 'password2', 'role', 'name']
