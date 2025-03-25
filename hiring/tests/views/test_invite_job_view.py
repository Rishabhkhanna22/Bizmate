from django.test import TestCase
from django.urls import reverse
from hiring.models import Notification, JobPosting, Jobseeker
from django.contrib.messages import get_messages

class InviteJobViewTestCase(TestCase):

    fixtures = [
        'hiring/tests/fixtures/users.json',
        'hiring/tests/fixtures/job_postings.json',
        'hiring/tests/fixtures/preferences.json'
    ]

    def setUp(self):
        self.client.login(username="@johndoe", password="Password123")
        self.url = reverse('invite_job', args=[1])

    def test_invite_view_url(self):
        self.assertEqual(self.url, '/invite/1/')
    
    def test_get_invite_job_not_logged_in(self):
        self.client.logout()
        response = self.client.get(self.url, follow=True)
        expected_redirect_url = f'{reverse('sign_in')}?next={self.url}'
        self.assertRedirects(response, expected_redirect_url, status_code=302, target_status_code=200)
    
    def test_get_invite_job_as_not_employer(self):
        self.client.logout()
        self.client.login(username="@bobsmith", password='Password123')
        
        response = self.client.get(self.url, follow=True)
        expected_redirect_url = reverse('home')
        self.assertRedirects(response, expected_redirect_url, status_code=302, target_status_code=200)
    
    def test_get_invite_job(self):
        response = self.client.get(self.url, follow=True)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed("invite_job.html")

        self.assertIn("job_postings", response.context)
        job_postings = response.context["job_postings"]
        self.assertIsInstance(job_postings[0], JobPosting)
        self.assertEqual(len(job_postings), 1)

        self.assertIn("jobseeker", response.context)
        jobseeker = response.context["jobseeker"]
        self.assertIsInstance(jobseeker, Jobseeker)
        self.assertEqual(jobseeker, Jobseeker.objects.first())

    def test_post_invite_job(self):
        response = self.client.post(self.url, follow=True)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed("invite_job.html")

        self.assertIn("job_postings", response.context)
        job_postings = response.context["job_postings"]
        self.assertIsInstance(job_postings[0], JobPosting)
        self.assertEqual(len(job_postings), 1)

        self.assertIn("jobseeker", response.context)
        jobseeker = response.context["jobseeker"]
        self.assertIsInstance(jobseeker, Jobseeker)
        self.assertEqual(jobseeker, Jobseeker.objects.first())

    def test_invalid_jobseeker_id(self):
        response = self.client.post(reverse('invite_job', args=[1000]), follow=True)
        self.assertEqual(response.status_code, 404)