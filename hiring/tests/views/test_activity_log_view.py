from django.test import TestCase
from django.urls import reverse

class ActivityLogViewTestCase(TestCase):

    fixtures = [
        'hiring/tests/fixtures/users.json',
        'hiring/tests/fixtures/preferences.json',
    ]

    def setUp(self):
        self.url = reverse('activity_log')
        self.client.login(username='@admin', password='Password123')

    def test_activity_log(self):
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'activity_log.html')

    def test_activity_log_context(self):
        response = self.client.get(self.url)
        self.assertIn('object_list', response.context)

    def test_redirect_if_not_admin(self):
        self.client.logout()
        self.client.login(username='@johndoe', password='Password123')
        response = self.client.get(self.url, follow=True)
        expected_redirect_url = reverse('dashboard')
        self.assertRedirects(response, expected_redirect_url, status_code=302)
