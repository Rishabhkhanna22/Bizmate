from django.test import TestCase, SimpleTestCase, Client
import importlib
from django.urls import reverse
from django.contrib.auth.models import User
from django.core.files.uploadedfile import SimpleUploadedFile
from .models import Jobseeker, Employer
from .forms import JobseekerSignUpForm, EmployerSignUpForm
import re  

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

class ProfileEditTests(TestCase):
    def setUp(self):
        self.client = Client()
        self.jobseeker_user = User.objects.create_user(username='jobseeker', password='password123')
        self.jobseeker_profile = Jobseeker.objects.create(
            user=self.jobseeker_user,
            first_name='John',
            last_name='Doe',
            education='BSc Computer Science',
            skills='Python, Django',
            experience='2 years of software development'
        )
        self.employer_user = User.objects.create_user(username='employer', password='password123')
        self.employer_profile = Employer.objects.create(
            user=self.employer_user,
            company_name='TechCorp',
            about='A leading software company'
    )
        self.client.login(username='jobseeker', password='password123')

    def test_jobseeker_edit_profile_get(self):
        response = self.client.get(reverse('edit_profile'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'edit_profile.html')
        self.assertContains(response, 'John') 

    def test_jobseeker_edit_profile_post(self):
        data = {
            'first_name': 'Jane',
            'last_name': 'Smith',
            'education': 'MSc Data Science',
            'skills': 'Python, Machine Learning',
            'experience': '3 years of data science'
        }
        response = self.client.post(reverse('edit_profile'), data)
        self.assertEqual(response.status_code, 302)  
        self.jobseeker_profile.refresh_from_db()  
        self.assertEqual(self.jobseeker_profile.first_name, 'Jane')
        self.assertEqual(self.jobseeker_profile.education, 'MSc Data Science')

    def test_employer_edit_profile_get(self):
        self.client.login(username='employer', password='password123')
        response = self.client.get(reverse('edit_profile'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'edit_profile.html')
        self.assertContains(response, 'TechCorp')
    
    def test_employer_edit_profile_post(self):
        self.client.login(username='employer', password='password123')
        data = {
            'company_name': 'NewTechCorp',
            'about': 'A tech company'
        }
        response = self.client.post(reverse('edit_profile'), data)
        self.assertEqual(response.status_code, 302)  
        self.employer_profile.refresh_from_db()
        self.assertEqual(self.employer_profile.company_name, 'NewTechCorp')
        self.assertEqual(self.employer_profile.about, 'A tech company')

    def test_edit_profile_no_profile_redirect(self):
        user_without_profile = User.objects.create_user(username='no_profile_user', password='password123')
        self.client.login(username='no_profile_user', password='password123')
        response = self.client.get(reverse('edit_profile'))
        self.assertEqual(response.status_code, 302)
        self.assertRedirects(response, reverse('dashboard'))

    def test_jobseeker_upload_cv(self):
        cv_file = SimpleUploadedFile("resume.pdf", b"dummy content", content_type="application/pdf")
        data = {
            'first_name': 'John',
            'last_name': 'Doe',
            'education': 'BSc Computer Science',
            'skills': 'Python, Django',
            'experience': '2 years of software development',
            'cv_file': cv_file
        }
        response = self.client.post(reverse('edit_profile'), data, format='multipart')
        self.assertEqual(response.status_code, 302) 
        self.jobseeker_profile.refresh_from_db()
        self.assertIsNotNone(self.jobseeker_profile.cv_file)
        self.assertTrue(self.jobseeker_profile.cv_file.name.endswith('.pdf'))

    def test_jobseeker_download_cv(self):
        self.jobseeker_profile.cv_file = SimpleUploadedFile("resume.pdf", b"dummy content", content_type="application/pdf")
        self.jobseeker_profile.save()
        response = self.client.get(reverse('download_cv'))
        self.assertEqual(response.status_code, 200)
        content_disposition = response['Content-Disposition']
        filename_match = re.search(r'filename="(.+)"', content_disposition)
        self.assertIsNotNone(filename_match, "Filename not found in Content-Disposition header")
        downloaded_filename = filename_match.group(1)
        self.assertTrue(downloaded_filename.endswith('.pdf'))

    def test_download_cv_no_file(self):
        response = self.client.get(reverse('download_cv'))
        self.assertEqual(response.status_code, 404)
        self.assertContains(response, "No CV uploaded", status_code=404)
