from django.test import TestCase
from django.urls import reverse

class LandingViewTestCase(TestCase):

    fixtures = [
        'hiring/tests/fixtures/users.json',
        'hiring/tests/fixtures/preferences.json',
    ]

    def setUp(self):
        self.url = reverse('landing')

    def test_landing_url(self):
        self.assertEqual(self.url, '/')

    def test_landing_view(self):
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'landing.html')

    def test_redirect_when_logged_in(self):
        self.client.login(username='@johndoe', password='Password123')
        response = self.client.get(self.url, follow=True)

        expected_redirect_url = reverse('dashboard')
        self.assertRedirects(response, expected_redirect_url, status_code=302, target_status_code=200)
        self.assertTemplateUsed(response, 'dashboard.html')
