from django.test import TestCase
from django.urls import reverse

class LandingViewTests(TestCase):
    def test_landing_view(self):
        response = self.client.get(reverse('landing'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'landing.html')