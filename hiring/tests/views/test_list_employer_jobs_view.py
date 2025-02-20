from django.test import TestCase
from django.urls import reverse
from django.contrib.auth.models import User

from hiring.forms import CreateJobForm
from hiring.models import JobPosting, Employer

class ListEmployerJobsTestCase(TestCase):

    fixtures = [
        'hiring/tests/fixtures/users.json',
        'hiring/tests/fixtures/job_postings.json',
        'hiring/tests/fixtures/preferences.json',
    ]

    def setUp(self):
        self.url = reverse('list_employer_jobs')
        self.client.login(username='@johndoe', password='Password123')

    def test_list_employer_job_url(self):
        self.assertEqual(self.url, '/list_employer_jobs/')

    def test_get_list_employer_job(self):
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'list_employer_jobs.html')
        
        self.assertIn('job_postings', response.context)
        job_postings = response.context['job_postings']
        self.assertTrue(job_postings.exists())
        self.assertTrue(isinstance(job_postings[0], JobPosting))
        self.assertEqual(job_postings[0].title, "Worker")

    def test_get_list_employer_job_as_not_employer(self):
        self.client.logout()
        other_user = User.objects.create_user(username='@janedoe', password='Password123')
        self.client.login(username="@janedoe", password='Password123')
        response = self.client.get(self.url, follow=True)
        expected_redirect_url = reverse('dashboard')
        self.assertRedirects(response, expected_redirect_url, status_code=302, target_status_code=200)

    def test_employer_no_created_jobs(self):
        other_user = User.objects.create_user(username='@janedoe', password='Password123')
        Employer.objects.create(
            user=other_user,
            company_name="The Jane Company",
            about="Making the Janes famous"
        )
        
        self.client.logout()
        self.client.login(username="@janedoe", password='Password123')
        
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'list_employer_jobs.html')
        
        self.assertIn('job_postings', response.context)
        job_postings = response.context['job_postings']
        self.assertFalse(job_postings.exists())
        
        