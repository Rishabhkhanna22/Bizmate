from django.test import TestCase
from django.urls import reverse
from hiring.models import Jobseeker, Employer, Company
from hiring.forms import JobseekerProfileForm, EmployerProfileForm
from django.core.files.uploadedfile import SimpleUploadedFile
from django.conf import settings
from django.contrib.auth.models import User
import os
from reportlab.pdfgen.canvas import Canvas

class EditProfileViewTestCase(TestCase):

    fixtures = [
        'hiring/tests/fixtures/users.json',
        'hiring/tests/fixtures/preferences.json',
    ]

    def setUp(self):
        self.url = reverse('profile')

    def test_edit_profile_url(self):
        self.assertEqual(self.url, '/profile/')

    def test_get_edit_profile_not_logged_in(self):
        response = self.client.get(self.url, follow=True)
        expected_redirect_url = f"{reverse('sign_in')}?next={self.url}"
        self.assertRedirects(response, expected_redirect_url, status_code=302, target_status_code=200)

    def test_get_edit_profile_view_as_jobseeker(self):
        self.client.login(username="@bobsmith", password="Password123")
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'profile.html')
        self.assertIn('form', response.context)
        self.assertIsInstance(response.context['form'], JobseekerProfileForm)
        self.assertFalse(response.context['form'].is_bound)

    def test_post_edit_profile_view_as_jobseeker(self):
        self.client.login(username="@bobsmith", password="Password123")
        data = {
            "first_name": "Bob",
            "last_name": "Smith",
            "email": "bob@example.com",
            "phone_number": "1234567890",
            "skills": "Collecting Oranges",
            "experience": "Worked as an orange farmer"
        }
        response = self.client.post(self.url, data, follow=True)
        self.assertRedirects(response, reverse('home'), status_code=302, target_status_code=200)
        jobseeker = Jobseeker.objects.first()
        self.assertEqual(jobseeker.skills, 'Collecting Oranges')
        self.assertEqual(jobseeker.experience, 'Worked as an orange farmer')

    def test_post_invalid_data_as_jobseeker(self):
        self.client.login(username="@bobsmith", password="Password123")
        jobseeker = Jobseeker.objects.first()
        old_skills = jobseeker.skills
        old_experience = jobseeker.experience
        data = {'sector': 123}
        response = self.client.post(self.url, data)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'profile.html')
        jobseeker.refresh_from_db()
        self.assertEqual(jobseeker.skills, old_skills)
        self.assertEqual(jobseeker.experience, old_experience)
        self.assertIn('form', response.context)
        self.assertIsInstance(response.context['form'], JobseekerProfileForm)
        self.assertTrue(response.context['form'].is_bound)
        self.assertTrue(response.context['form'].errors)

    def test_get_edit_profile_view_as_employer(self):
        self.client.login(username="@johndoe", password="Password123")
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'profile.html')

        self.assertIn('form', response.context)
        self.assertIsInstance(response.context['form'], EmployerProfileForm)
        self.assertFalse(response.context['form'].is_bound)

    def test_post_edit_profile_view_as_employer(self):
        self.client.login(username="@johndoe", password="Password123")
        data = {'first_name':"John", "last_name": "Doe", "email": "johndoe@example.com", 
                'about':'Being a Company', 'comp_name': "Doe Company", 'company_description': "Doing Doe things"}
        response = self.client.post(self.url, data, follow=True)

        if 'form' in response.context:
            print("Form Errors:", response.context['form'].errors)
            expected_redirect_url = reverse('home')
            self.assertRedirects(response, expected_redirect_url, status_code=302, target_status_code=200)
            employer = Employer.objects.first()
            self.assertEqual(employer.about, 'Being a company')

    def test_post_invalid_data_as_employer(self):
        self.client.login(username="@johndoe", password="Password123")
        employer = Employer.objects.first()
        old_about = employer.about
        data = {'company_name': 9999}
        response = self.client.post(self.url, data)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'profile.html')
        employer.refresh_from_db()
        self.assertEqual(employer.about, old_about)
        self.assertIn('form', response.context)
        self.assertIsInstance(response.context['form'], EmployerProfileForm)
        self.assertTrue(response.context['form'].is_bound)
        self.assertTrue(response.context['form'].errors)

    def test_jobseeker_upload_cv(self):
        self.client.login(username="@bobsmith", password="Password123")
        test_cv_path = os.path.join(settings.MEDIA_ROOT, 'cv_files')
        os.makedirs(test_cv_path, exist_ok=True)

        cv_file = Canvas("hello.pdf")
        cv_file.setFont("Times-Roman", 18)
        cv_file.drawString(72, 72, "Hello, World!")
        cv_file.save()
        data = {
            "first_name": "Bob",
            "last_name": "Smith",
            "email": "bob@example.com",
            "phone_number": "1234567890",
            "skills": "Collecting Oranges",
            "experience": "Worked as an orange farmer",
            'cv_file': open("hello.pdf", 'rb')
        }

        response = self.client.post(reverse('profile'), data, format='multipart', follow=True)
        expected_redirect_url = reverse('home')
        self.assertRedirects(response, expected_redirect_url, status_code=302, target_status_code=200)

        jobseeker = Jobseeker.objects.first()
        self.assertIsNotNone(jobseeker.cv_file)
        self.assertTrue(jobseeker.cv_file.name.endswith('.pdf'))
        file_path = jobseeker.cv_file.path
        self.assertTrue(os.path.exists(file_path), f"File {file_path} does not exist!")
        self.assertEqual(jobseeker.parsed_cv_data, "Hello, World!\n")
        os.remove("hello.pdf")
        jobseeker.cv_file.delete()

    def test_get_edit_jobseeker_profile_view_as_admin_user(self):
        self.client.login(username="@admin", password="Password123")
        response = self.client.get(f"{self.url}?user_id={Jobseeker.objects.first().user.id}")
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'profile.html')

        self.assertIn('form', response.context)
        self.assertIsInstance(response.context['form'], JobseekerProfileForm)

    def test_post_edit_jobseeker_profile_view_as_admin_user(self):
        self.client.login(username="@admin", password="Password123")
        data = {
            "first_name": "Bob",
            "last_name": "Smith",
            "email": "bob@example.com",
            "phone_number": "1234567890",
            "skills": "Editing Skills",
            "experience": "Admin edited experience"
        }

        response = self.client.post(f"{self.url}?user_id={Jobseeker.objects.first().user.id}", data, follow=True)
        self.assertRedirects(response, reverse('admin_dashboard'), status_code=302, target_status_code=200)

        jobseeker = Jobseeker.objects.first()
        self.assertEqual(jobseeker.skills, 'Editing Skills')
        self.assertEqual(jobseeker.experience, 'Admin edited experience')

    def test_get_edit_employer_profile_view_as_admin_user(self):
        self.client.login(username="@admin", password="Password123")
        response = self.client.get(f"{self.url}?user_id={Employer.objects.first().user.id}")
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'profile.html')

        self.assertIn('form', response.context)
        self.assertIsInstance(response.context['form'], EmployerProfileForm)

    def test_post_edit_employer_profile_view_as_admin_user(self):
        self.client.login(username="@admin", password="Password123")
        data = {'first_name':"John", "last_name": "Doe", "email": "johndoe@example.com", 
                'about':'Admin edited about', 'comp_name': "Doe Company", 'company_description': "Doing Doe things"}
        response = self.client.post(f"{self.url}?user_id={Employer.objects.first().user.id}", data, follow=True)
        self.assertRedirects(response, reverse('admin_dashboard'), status_code=302, target_status_code=200)

        employer = Employer.objects.first()
        self.assertEqual(employer.about, 'Admin edited about')

    def test_get_edit_non_existent_user_profile_view_as_admin_user_is_invalid(self):
        self.client.login(username="@admin", password="Password123")
        response = self.client.get(f"{self.url}?user_id={9999}")

        self.assertEqual(response.status_code, 404)

    def test_get_edit_profile_view_as_admin_no_args(self):
        self.client.login(username="@admin", password="Password123")
        response = self.client.get(self.url, follow=True)
        self.assertRedirects(response, reverse('admin_dashboard'), status_code=302, target_status_code=200)
