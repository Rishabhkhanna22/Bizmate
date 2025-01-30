from django.test import TestCase
from django.contrib.auth.models import User
from .models import Jobseeker, Employer
from .forms import SignUpForm

class UserProfileTests(TestCase):
    def test_create_jobseeker(self):
        # Create a new user
        user = User.objects.create_user(username='jobseeker', password='password')
        # Create a new Jobseeker profile
        jobseeker = Jobseeker.objects.create(user=user, name='Jobseeker')
        # Check that the user and Jobseeker profile were created successfully
        self.assertEqual(user.username, 'jobseeker')
        self.assertEqual(jobseeker.name, 'Jobseeker')

    def test_create_employer(self):
        # Create a new user
        user = User.objects.create_user(username='employer', password='password')
        # Create a new Employer profile
        employer = Employer.objects.create(user=user, name='Employer')
        # Check that the user and Employer profile were created successfully
        self.assertEqual(user.username, 'employer')
        self.assertEqual(employer.name, 'Employer')

class SignUpFormTests(TestCase):
    def test_valid_form(self):
        # Create a valid form
        form_data = {
            'username': 'testuser',
            'password1': 'complicatedPassword123',
            'password2': 'complicatedPassword123',
            'role': 'jobseeker',
            'name': 'Test User'
        }
        form = SignUpForm(data=form_data)
        # Check that the form is valid
        self.assertTrue(form.is_valid())

    def test_invalid_form(self):
        # Create an invalid form with mismatched passwords
        form_data = {
            'username': 'testuser',
            'password1': 'password123',
            'password2': 'password456',
            'role': 'jobseeker',
            'name': 'Test User'
        }
        form = SignUpForm(data=form_data)
        # Check that the form is invalid
        self.assertFalse(form.is_valid())
