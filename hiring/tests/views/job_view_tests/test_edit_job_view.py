from django.test import TestCase
from django.urls import reverse
from django.contrib.auth.models import User

from hiring.forms import CreateJobForm
from hiring.models import JobPosting, Company

class EditJobTestCase(TestCase):

    fixtures = [
        'hiring/tests/fixtures/users.json',
        'hiring/tests/fixtures/job_postings.json',
        'hiring/tests/fixtures/preferences.json',
    ]

    def setUp(self):
        self.client.login(username='@johndoe', password='Password123')
        self.job = JobPosting.objects.first()
        self.url = reverse('edit_job', args=[self.job.id])
        self.form_input = {
            "title": "Worker2",
            "str_company": "Doe Company",
            "description": "Work in our company to earn money and do a job.",
            "salary": "30000",
            "sector": 1,
            "availabilities": [1],
            "location": 8,
        }

    def test_edit_job_url(self):
        self.assertEqual(self.url, f'/job/{self.job.id}/update/')

    def test_get_edit_job(self):
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'hiring/jobposting_update_form.html')
        
        self.assertIn('form', response.context)
        form = response.context['form']
        self.assertTrue(isinstance(form, CreateJobForm))
        self.assertFalse(form.is_bound)

    def test_get_edit_job_logged_out(self):
        self.client.logout()

        response = self.client.get(self.url, follow=True)
        expected_redirect_url = f'/sign_in/?next={self.url}'
        self.assertRedirects(response, expected_redirect_url, status_code=302, target_status_code=200)

    def test_get_edit_job_as_not_employer(self):
        self.client.logout()
        self.client.login(username="@bobsmith", password='Password123')

        response = self.client.get(self.url, follow=True)
        expected_redirect_url = reverse('home')
        self.assertRedirects(response, expected_redirect_url, status_code=302, target_status_code=200)
    
    def test_get_edit_job_as_admin_user(self):
        self.client.logout()
        self.client.login(username="@admin", password='Password123')

        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'hiring/jobposting_update_form.html')
        
        self.assertIn('form', response.context)
        form = response.context['form']
        self.assertTrue(isinstance(form, CreateJobForm))
        self.assertFalse(form.is_bound)

    def test_post_with_valid_data(self):
        before_count = JobPosting.objects.count()
        response = self.client.post(self.url, self.form_input, follow = True)
        after_count = JobPosting.objects.count()
        
        self.assertEqual(after_count, before_count)
        self.assertEqual(JobPosting.objects.first().title, self.form_input['title'])
        
        expected_redirect_url = reverse('list_employer_jobs')
        self.assertRedirects(response, expected_redirect_url, status_code=302, target_status_code=200)

    def test_post_with_invalid_data(self):
        before_count = JobPosting.objects.count()
        self.form_input['salary'] = 'S'
        response = self.client.post(self.url, self.form_input, follow = True)
        after_count = JobPosting.objects.count()
        
        self.assertEqual(after_count, before_count)

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'hiring/jobposting_update_form.html')

        self.assertIn('form', response.context)
        form = response.context['form']
        self.assertTrue(isinstance(form, CreateJobForm))
        self.assertTrue(form.is_bound)

    def test_get_with_invalid_job_id(self):
        response = self.client.get(reverse('edit_job', args=[10]))
        self.assertEqual(response.status_code, 404)
    
    def test_user_not_job_creator(self):
        other_user = User.objects.get(username='@zuck')
        self.job.created_by = other_user
        self.job.company = other_user.employer.company_name
        self.job.save()

        response = self.client.get(self.url, follow=True)
        self.assertEqual(response.status_code, 404)
