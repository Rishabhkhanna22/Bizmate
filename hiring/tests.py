from django.test import TestCase, SimpleTestCase
import importlib
from django.urls import reverse
from django.contrib.auth.models import User
from .models import Jobseeker, Employer
from .forms import JobseekerSignUpForm, EmployerSignUpForm

class UserProfileTests(TestCase):
    def test_create_jobseeker(self):
        user = User.objects.create_user(username='jobseeker', password='password')
        jobseeker = Jobseeker.objects.create(user=user, first_name='John', last_name='Doe')
        self.assertEqual(user.username, 'jobseeker')
        self.assertEqual(jobseeker.first_name, 'John')
        self.assertEqual(jobseeker.last_name, 'Doe')
        self.assertEqual(jobseeker.get_fullname, 'John Doe')
        self.assertEqual(str(jobseeker), 'Jobseeker: John Doe')

    def test_create_employer(self):
        user = User.objects.create_user(username='employer', password='password')
        employer = Employer.objects.create(user=user, company_name='Tech Corp', about='About the company')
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

class LandingViewTests(TestCase):
    def test_landing_view(self):
        response = self.client.get(reverse('landing'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'landing.html')

class AccountTypeViewTests(TestCase):
    def test_account_type_view(self):
        response = self.client.get(reverse('account_type'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'account_type.html')

class EmployerSignUpViewTests(TestCase):
    def test_employer_signup_view_get(self):
        response = self.client.get(reverse('employer_signup'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'employer_signup.html')

    def test_employer_signup_view_post_valid(self):
        form_data = {
            'username': 'employer',
            'password': 'password',
            'company_name': 'Tech Corp'
        }
        response = self.client.post(reverse('employer_signup'), data=form_data)
        self.assertEqual(response.status_code, 302)
        self.assertTrue(User.objects.filter(username='employer').exists())
        self.assertTrue(Employer.objects.filter(user__username='employer').exists())
        self.assertRedirects(response, reverse('dashboard'))

    def test_employer_signup_view_post_invalid(self):
        form_data = {
            'username': '',
            'password': 'password',
            'company_name': 'Tech Corp'
        }
        response = self.client.post(reverse('employer_signup'), data=form_data)
        self.assertEqual(response.status_code, 200)
        self.assertFalse(User.objects.filter(username='').exists())
        self.assertFalse(Employer.objects.filter(company_name='Tech Corp').exists())

class JobseekerSignUpViewTests(TestCase):
    def test_jobseeker_signup_view_get(self):
        response = self.client.get(reverse('jobseeker_signup'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'jobseeker_signup.html')

    def test_jobseeker_signup_view_post_valid(self):
        form_data = {
            'username': 'jobseeker',
            'password': 'password',
            'fullname': 'John Doe'
        }
        response = self.client.post(reverse('jobseeker_signup'), data=form_data)
        self.assertEqual(response.status_code, 302)
        self.assertTrue(User.objects.filter(username='jobseeker').exists())
        self.assertTrue(Jobseeker.objects.filter(user__username='jobseeker').exists())
        self.assertRedirects(response, reverse('dashboard'))

    def test_jobseeker_signup_view_post_invalid(self):
        form_data = {
            'username': '',
            'password': 'password',
            'fullname': 'John Doe'
        }
        response = self.client.post(reverse('jobseeker_signup'), data=form_data)
        self.assertEqual(response.status_code, 200)
        self.assertFalse(User.objects.filter(username='').exists())
        self.assertFalse(Jobseeker.objects.filter(user__first_name='John').exists())

class DashboardViewTests(TestCase):
    def test_dashboard_view(self):
        user = User.objects.create_user(username='testuser', password='password')
        self.client.login(username='testuser', password='password')
        response = self.client.get(reverse('dashboard'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'dashboard.html')
