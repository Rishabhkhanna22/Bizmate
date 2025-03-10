from django.test import TestCase
from django.urls import reverse
from django.contrib.auth.models import User

class AdminDashboardViewCase(TestCase):

    fixtures = [
        'hiring/tests/fixtures/users.json',
        'hiring/tests/fixtures/job_postings.json',
        'hiring/tests/fixtures/preferences.json',
    ]

    def setUp(self):
        self.admin_user = User.objects.create_user(username='admin', password='pass123', is_staff=True)
        self.admin_user.save()

        self.url = reverse('admin_dashboard')
        self.client.login(username='admin', password='pass123')

    def test_admin_dashboard_accessible(self):
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'admin_dashboard.html')

    def test_admin_dashboard_context(self):
        response = self.client.get(self.url)
        self.assertIn('jobseekers', response.context)
        self.assertIn('employers', response.context)
        self.assertIn('job_postings', response.context)
        self.assertIn('applications', response.context)
        self.assertIn('jobseeker_sector_counts', response.context)
        self.assertIn('job_posting_sector_counts', response.context)
        self.assertIn('sectors', response.context)

    def test_redirect_if_not_admin(self):
        self.client.logout()
        regular_user = User.objects.create_user(username='user', password='pass123')
        self.client.login(username='user', password='pass123')
        response = self.client.get(self.url, follow=True)
        expected_redirect_url = reverse('dashboard')
        self.assertRedirects(response, expected_redirect_url, status_code=302)