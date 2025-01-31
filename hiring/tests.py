from django.test import TestCase
from django.urls import reverse
from django.contrib.auth.models import User
from .models import Jobseeker, Employer
from .forms import JobseekerSignUpForm, EmployerSignUpForm

class UserProfileTests(TestCase):
    def test_create_jobseeker(self):
        # Create a new user
        user = User.objects.create_user(username='jobseeker', password='password')
        # Create a new Jobseeker profile
        jobseeker = Jobseeker.objects.create(user=user)
        user.first_name = 'John'
        user.last_name = 'Doe'
        user.save()
        # Check that the user and Jobseeker profile were created successfully
        self.assertEqual(user.username, 'jobseeker')
        self.assertEqual(jobseeker.first_name, 'John')
        self.assertEqual(jobseeker.last_name, 'Doe')
        self.assertEqual(jobseeker.get_fullname(), 'John Doe')
        self.assertEqual(str(jobseeker), 'Jobseeker: John Doe')

    def test_create_employer(self):
        # Create a new user
        user = User.objects.create_user(username='employer', password='password')
        # Create a new Employer profile
        employer = Employer.objects.create(user=user, company_name='Tech Corp', about='About the company')
        # Check that the user and Employer profile were created successfully
        self.assertEqual(user.username, 'employer')
        self.assertEqual(employer.company_name, 'Tech Corp')
        self.assertEqual(employer.about, 'About the company')
        self.assertEqual(str(employer), 'Employer: Tech Corp')

class SignUpFormTests(TestCase):
    def test_valid_jobseeker_signup_form(self):
        form_data = {
            'username': 'jobseeker',
            'password': 'password',
            'fullname': 'John Doe'
        }
        form = JobseekerSignUpForm(data=form_data)
        self.assertTrue(form.is_valid())

    def test_valid_employer_signup_form(self):
        form_data = {
            'username': 'employer',
            'password': 'password',
            'company_name': 'Tech Corp'
        }
        form = EmployerSignUpForm(data=form_data)
        self.assertTrue(form.is_valid())

    def test_invalid_jobseeker_signup_form(self):
        form_data = {
            'username': '',
            'password': 'password',
            'fullname': 'John Doe'
        }
        form = JobseekerSignUpForm(data=form_data)
        self.assertFalse(form.is_valid())

    def test_invalid_employer_signup_form(self):
        form_data = {
            'username': 'employer',
            'password': '',
            'company_name': 'Tech Corp'
        }
        form = EmployerSignUpForm(data=form_data)
        self.assertFalse(form.is_valid())

class SignUpViewTests(TestCase):
    def test_signup_view_get(self):
        # Test the signup page view with a GET request
        response = self.client.get(reverse('signup'))
        # Check that the response status code is 200
        self.assertEqual(response.status_code, 200)
        # Check that the correct template is used
        self.assertTemplateUsed(response, 'signup.html')

    def test_signup_view_post_valid(self):
        # Test the signup page view with a valid POST request
        form_data = {
            'username': 'testuser',
            'password': 'password123',
            'role': 'jobseeker',
            'name': 'Test User'
        }
        response = self.client.post(reverse('signup'), data=form_data)
        if response.status_code != 302:
            print(response.content)
        # Check that the response status code is 302 (redirect)
        self.assertEqual(response.status_code, 302)
        # Check that the user was created successfully
        self.assertTrue(User.objects.filter(username='testuser').exists())
        self.assertTrue(Jobseeker.objects.filter(user__username='testuser').exists())

class LandingViewTests(TestCase):
    def test_landing_view(self):
        # Test the landing page view
        response = self.client.get(reverse('landing'))
        # Check that the response status code is 200
        self.assertEqual(response.status_code, 200)
        # Check that the correct template is used
        self.assertTemplateUsed(response, 'landing.html')

class DashboardViewTests(TestCase):
    def test_dashboard_view(self):
        # Create a new user and log them in
        user = User.objects.create_user(username='testuser', password='password')
        self.client.login(username='testuser', password='password')
        # Test the dashboard page view
        response = self.client.get(reverse('dashboard'))
        # Check that the response status code is 200
        self.assertEqual(response.status_code, 200)
        # Check that the correct template is used
        self.assertTemplateUsed(response, 'dashboard.html')
