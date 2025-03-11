from django.test import TestCase
from django.urls import reverse
from hiring.models import Jobseeker, Employer
from hiring.forms import JobseekerProfileForm, EmployerProfileForm
from django.core.files.uploadedfile import SimpleUploadedFile

class EditProfileViewTestCase(TestCase):

    fixtures = ['hiring/tests/fixtures/users.json']

    def setUp(self):
        self.url = reverse('edit_profile')

    def test_edit_profile_url(self):
        self.assertEqual(self.url, '/edit_profile/')
    
    def test_get_edit_profile_not_logged_in(self):
        response = self.client.get(self.url, follow=True)
        expected_redirect_url = f'{reverse('login')}?next=/edit_profile/'
        self.assertRedirects(response, expected_redirect_url, status_code=302, target_status_code=200)

    def test_get_edit_profile_view_as_jobseeker(self):
        self.client.login(username="@bobsmith", password="Password123")
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'edit_profile.html')

        self.assertIn('form', response.context)
        form = response.context['form']
        self.assertTrue(isinstance(form, JobseekerProfileForm))
        self.assertFalse(form.is_bound)

    def test_post_edit_profile_view_as_jobseeker(self):
        self.client.login(username="@bobsmith", password="Password123")
        data = {
            'skills': 'Collecting Oranges',
            'experience': 'Worked as an orange farmer'
        }
        response = self.client.post(self.url, data, follow=True)
        expected_redirect_url = reverse('dashboard')
        self.assertRedirects(response, expected_redirect_url, status_code=302, target_status_code=200)

        self.assertEqual(Jobseeker.objects.first().skills, 'Collecting Oranges')
        self.assertEqual(Jobseeker.objects.first().experience, 'Worked as an orange farmer')

    def test_post_invalid_data_as_jobseeker(self):
        self.client.login(username="@bobsmith", password="Password123")
        data = {
            'sector': 123,
            'skills': 'Collecting Oranges',
            'experience': 'Worked as an orange farmer'
        }
        response = self.client.post(self.url, data)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'edit_profile.html')

        self.assertEqual(Jobseeker.objects.first().skills, 'Collecting Bananas')
        self.assertEqual(Jobseeker.objects.first().experience, 'Worked as a banana farmer')

        self.assertIn('form', response.context)
        form = response.context['form']
        self.assertTrue(isinstance(form, JobseekerProfileForm))
        self.assertTrue(form.is_bound)

        self.assertTrue(form.errors)

    def test_get_edit_profile_view_as_employer(self):
        self.client.login(username="@johndoe", password="Password123")
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'edit_profile.html')

        self.assertIn('form', response.context)
        form = response.context['form']
        self.assertTrue(isinstance(form, EmployerProfileForm))
        self.assertFalse(form.is_bound)

    def test_post_edit_profile_view_as_employer(self):
        self.client.login(username="@johndoe", password="Password123")
        data = {
            'company_name': 'John Company',
            'about': 'Being a company'
        }
        response = self.client.post(self.url, data, follow=True)
        expected_redirect_url = reverse('dashboard')
        self.assertRedirects(response, expected_redirect_url, status_code=302, target_status_code=200)

        self.assertEqual(Employer.objects.first().company_name, 'John Company')
        self.assertEqual(Employer.objects.first().about, 'Being a company')

    def test_post_invalid_data_as_employer(self):
        self.client.login(username="@johndoe", password="Password123")
        data = {
            'company_name': 'x' * 51,
            'about': 'Being a company'
        }
        response = self.client.post(self.url, data)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'edit_profile.html')

        self.assertEqual(Employer.objects.first().company_name, 'Doe Company')
        self.assertEqual(Employer.objects.first().about, 'test')

        self.assertIn('form', response.context)
        form = response.context['form']
        self.assertTrue(isinstance(form, EmployerProfileForm))
        self.assertTrue(form.is_bound)

        self.assertTrue(form.errors)

    def test_get_edit_profile_view_as_neither_jobseeker_nor_employer(self):
        Employer.objects.first().delete()
        self.client.login(username="@johndoe", password="Password123")
        response = self.client.get(self.url, follow=True)
        expected_redirect_url = reverse('dashboard')
        self.assertRedirects(response, expected_redirect_url, status_code=302, target_status_code=200)

    def test_jobseeker_upload_cv(self):
        self.client.login(username="@bobsmith", password="Password123")
        
        cv_file = SimpleUploadedFile("resume.pdf", b"dummy content", content_type="application/pdf")
        data = {
            'cv_file': cv_file
        }
        
        response = self.client.post(reverse('edit_profile'), data, format='multipart', follow=True)
        expected_redirect_url = reverse('dashboard')
        self.assertRedirects(response, expected_redirect_url, status_code=302, target_status_code=200)

        self.assertIsNotNone(Jobseeker.objects.first().cv_file)
        self.assertTrue(Jobseeker.objects.first().cv_file.name.endswith('.pdf'))
    
    def test_get_edit_jobseeker_profile_view_as_admin_user(self):
        self.client.login(username="@admin", password="Password123")
        response = self.client.get(f"{self.url}?user_id={Jobseeker.objects.first().user.id}")
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'edit_profile.html')

        self.assertIn('form', response.context)
        form = response.context['form']
        self.assertTrue(isinstance(form, JobseekerProfileForm))
        self.assertFalse(form.is_bound)
    
    def test_post_edit_jobseeker_profile_view_as_admin_user(self):
        self.client.login(username="@admin", password="Password123")
        data = {
            'skills': 'Collecting Oranges',
            'experience': 'Worked as an orange farmer'
        }
        response = self.client.post(f"{self.url}?user_id={Jobseeker.objects.first().user.id}", data, follow=True)
        expected_redirect_url = reverse('dashboard')
        self.assertRedirects(response, expected_redirect_url, status_code=302, target_status_code=200)

        self.assertEqual(Jobseeker.objects.first().skills, 'Collecting Oranges')
        self.assertEqual(Jobseeker.objects.first().experience, 'Worked as an orange farmer')

    def test_get_edit_employer_profile_view_as_admin_user(self):
        self.client.login(username="@admin", password="Password123")
        response = self.client.get(f"{self.url}?user_id={Employer.objects.first().user.id}")
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'edit_profile.html')

        self.assertIn('form', response.context)
        form = response.context['form']
        self.assertTrue(isinstance(form, EmployerProfileForm))
        self.assertFalse(form.is_bound)