from django import forms

# Custom sign-up form inheriting from the built-in UserCreationForm
class SignUpForm(forms.Form):
    # Choices for the role field
    ROLE_CHOICES = [
        ('jobseeker', 'Jobseeker'),
        ('employer', 'Employer'),
    ]
    # Name field with a maximum length of 100 characters
    first_name = forms.CharField(max_length=100)
    # Username field with a maximum length of 100 characters
    username = forms.CharField(max_length=100)
    # Password field with a maximum length of 100 characters
    password = forms.CharField(max_length=100)
    # Role field with the choices above
    role = forms.ChoiceField(choices=ROLE_CHOICES) 

class EmployerSignUpForm(forms.Form):
    # Name field with a maximum length of 50 characters
    company_name = forms.CharField(max_length=50)
    # Username field with a maximum length of 100 characters
    username = forms.CharField(max_length=100)
    # Password field with a maximum length of 100 characters
    password = forms.CharField(max_length=100)
