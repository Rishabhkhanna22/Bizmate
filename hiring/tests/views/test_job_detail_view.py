from django.test import TestCase
from django.urls import reverse
from django.contrib.auth.models import User
from hiring.models import Favourite, Jobseeker, JobPosting

class JobDetailViewTestCase(TestCase):

    fixtures = [
        'hiring/tests/fixtures/users.json',
        'hiring/tests/fixtures/job_postings.json',
        'hiring/tests/fixtures/preferences.json'
        ]

    def setUp(self):
        self.job = JobPosting.objects.first()
        self.client.login(username="@bobsmith", password="Password123")
        self.url = reverse('job_detail', args=[1])

    def test_job_detail_url(self):
        self.assertEqual(self.url, '/jobs/1/')
    
    def test_get_job_detail_not_logged_in(self):
        self.client.logout()
        response = self.client.get(self.url, follow=True)
        expected_redirect_url = f'{reverse('login')}?next=/jobs/1/'
        self.assertRedirects(response, expected_redirect_url, status_code=302, target_status_code=200)

    def test_get_job_detail_as_employer(self):
        self.client.logout()
        self.client.login(username="@johndoe", password='Password123')
        
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed('hiring/jobposting_detail.html')
        
        self.assertIn('job', response.context)
        self.assertIsInstance(response.context['job'], JobPosting)
        self.assertEqual(response.context['job'], self.job)

    def test_get_job_detail_as_jobseeker(self):
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed('hiring/jobposting_detail.html')
        
        self.assertIn('job', response.context)
        self.assertIsInstance(response.context['job'], JobPosting)
        self.assertEqual(response.context['job'], self.job)
        
    def test_get_invalid_job_detail(self):
        response = self.client.get(reverse('job_detail', args=[1000]), follow=True)
        self.assertEqual(response.status_code, 404)