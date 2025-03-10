from django.test import TestCase
from django.urls import reverse
from django.contrib.auth.models import User
from hiring.models import Jobseeker, Application, JobPosting

class DashboardViewTestCase(TestCase):

    fixtures = [
        'hiring/tests/fixtures/users.json',
        'hiring/tests/fixtures/job_postings.json',
        'hiring/tests/fixtures/preferences.json'
        ]

    def setUp(self):
        self.url = reverse('dashboard')
        self.client.login(username='@bobsmith', password='Password123')

    def test_dashboard_url(self):
        self.assertEqual(self.url, '/dashboard/')

    def test_dashboard_view(self):
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'dashboard.html')

        self.assertIn('applications', response.context)
        applications = response.context['applications']
        self.assertFalse(applications)

    def test_view_with_filters(self):
        jobseeker = Jobseeker.objects.first()
        jobposting = JobPosting.objects.first()
        Application.objects.create(jobseeker=jobseeker, job_posting=jobposting, status='IN')
        
        response = self.client.get(f'{self.url}?status=IN&sort=oldest)')
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'dashboard.html')

        self.assertIn('applications', response.context)
        applications = response.context['applications']
        self.assertTrue(applications)

    #TODO: dashboard view for employer should be different to jobseeker so eventually this test must
    #be altered
    def test_dashboard_view_as_employer(self):
        self.client.logout()
        self.client.login(username='@johndoe', password='Password123')

        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'dashboard.html')

        self.assertIn('applications', response.context)
        applications = response.context['applications']
        self.assertFalse(applications)

    def test_redirect_when_not_logged_in(self):
        self.client.logout()
        response = self.client.get(self.url, follow=True)

        expected_redirect_url = f'{reverse('login')}?next=/dashboard/'
        self.assertRedirects(response, expected_redirect_url, status_code=302, target_status_code=200)
        self.assertTemplateUsed(response, 'login.html')