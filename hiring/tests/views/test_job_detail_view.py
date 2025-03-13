from django.test import TestCase
from django.urls import reverse
from django.contrib.auth.models import User
from hiring.models import Favourite, Jobseeker, JobPosting


class JobDetailViewTestCase(TestCase):
    """Test job posting detail view."""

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

    def test_unauthenticated_user_can_access_view(self):
        self.client.logout()
        response = self.client.get(self.url, follow=True)
        self.assertEqual(response.status_code, 200)

    def test_employer_cannot_access_view(self):
        self.client.logout()
        self.client.login(username="@johndoe", password='Password123')

        response = self.client.get(self.url, follow=True)
        self.assertRedirects(response, reverse("dashboard"), status_code=302, target_status_code=200)

    def test_get_job_detail_as_jobseeker(self):
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed('hiring/jobposting_detail.html')
        
        self.assertIn('jobposting', response.context)
        self.assertIsInstance(response.context['jobposting'], JobPosting)
        self.assertEqual(response.context['jobposting'], self.job)
        
    def test_get_invalid_job_detail(self):
        response = self.client.get(reverse('job_detail', args=[1000]), follow=True)
        self.assertEqual(response.status_code, 404)
