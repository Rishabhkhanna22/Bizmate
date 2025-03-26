from django.test import TestCase
from django.urls import reverse
from django.conf import settings
from django.contrib.auth.models import User

from hiring.models import Jobseeker, Application, JobPosting

class HomeViewTestCase(TestCase):
    """Test dashboard view."""

    fixtures = [
        'hiring/tests/fixtures/users.json',
        'hiring/tests/fixtures/job_postings.json',
        'hiring/tests/fixtures/preferences.json'
    ]

    def setUp(self):
        self.url = reverse('home')

    def test_home_url(self):
        self.assertEqual(self.url, '/home/')

    def test_home_view_unauthenticated_redirects(self):
        response = self.client.get(self.url, follow=True)
        self.assertRedirects(response, f"{settings.LOGIN_URL}?next={self.url}", status_code=302, target_status_code=200)

    def test_home_view_admin(self):
        self.client.login(username='@admin', password='Password123')
        response = self.client.get(self.url, follow=True)
        self.assertRedirects(response, reverse("admin_dashboard"), status_code=302, target_status_code=200)
        self.assertTemplateUsed(response, 'admin_dashboard.html')

    def test_home_view_employer(self):
        self.client.login(username='@johndoe', password='Password123')
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'home.html')
        self.assertTemplateUsed(response, 'partials/navbar_links/employer.html')

    def test_home_view_jobseeker(self):
        self.client.login(username='@bobsmith', password='Password123')
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'home.html')
        self.assertTemplateUsed(response, 'partials/navbar_links/jobseeker.html')