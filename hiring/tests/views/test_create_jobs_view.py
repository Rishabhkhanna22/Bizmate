from django.test import TestCase
from django.urls import reverse
from django.contrib.auth.models import User

from hiring.forms import CreateJobForm
from hiring.models import JobListing

class CreateJobTestCase(TestCase):

    fixtures = [
        'hiring/tests/fixtures/default_employer.json',
        'hiring/tests/fixtures/days_of_week.json',
        'hiring/tests/fixtures/job_types.json',
        'hiring/tests/fixtures/remote_options.json'
    ]

    def setUp(self):
        self.url = reverse('create_job')
        self.user = User.objects.get(username='@johndoe')
        self.client.login(username='@johndoe', password='Password123')
        self.form_input = {
            "title": "Worker2",
            "company": "Doe Company",
            "description": "Work in our company to earn money and do a job.",
            "sector": "Doing Work",
            "location": "London, England",
            "postcode": "ABC",
            "salary_format": "Y",
            "salary": "30000",
            "start_time": "9:00",
            "end_time": "17:00"
        }

    def test_create_job_url(self):
        self.assertEqual(self.url, '/create_job/')

    def test_get_create_job(self):
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'create_job.html')
        
        self.assertIn('form', response.context)
        form = response.context['form']
        self.assertTrue(isinstance(form, CreateJobForm))
        self.assertFalse(form.is_bound)

    def test_post_with_valid_data(self):
        before_count = JobListing.objects.count()
        response = self.client.post(self.url, self.form_input, follow = True)
        after_count = JobListing.objects.count()
        self.assertEqual(after_count, before_count + 1)
        expected_redirect_url = reverse('list_employer_jobs')
        self.assertRedirects(response, expected_redirect_url, status_code=302, target_status_code=200)

    def test_post_with_invalid_data(self):
        before_count = JobListing.objects.count()
        self.form_input['salary'] = 'S'
        response = self.client.post(self.url, self.form_input, follow = True)
        after_count = JobListing.objects.count()
        self.assertEqual(after_count, before_count)

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'create_job.html')

        self.assertIn('form', response.context)
        form = response.context['form']
        self.assertTrue(isinstance(form, CreateJobForm))
        self.assertTrue(form.is_bound)

    #TODO: Fix test not going to the exception pathway by creating an integrity error.
    def test_post_non_unique(self):
        before_count = JobListing.objects.count()
        self.form_input['title'] = 'Worker'
        response = self.client.post(self.url, self.form_input, follow = True)
        after_count = JobListing.objects.count()
        self.assertEqual(after_count, before_count)

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'create_job.html')

        self.assertIn('form', response.context)
        form = response.context['form']
        self.assertTrue(isinstance(form, CreateJobForm))
        self.assertTrue(form.is_bound)

        