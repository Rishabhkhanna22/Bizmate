from django.test import TestCase
from django.urls import reverse
from django.contrib.auth.models import User


class EmployerDetailViewTestCase(TestCase):
    """Test employer detail view."""

    fixtures = [
        'hiring/tests/fixtures/users.json',
        'hiring/tests/fixtures/job_postings.json',
        'hiring/tests/fixtures/preferences.json',
    ]

    def setUp(self):
        self.url = reverse("employer_detail", args=[1])
        self.client.login(username="@bobsmith", password="Password123")

    def test_employer_detail_url(self):
        self.assertEqual(self.url, "/employer/1/")

    def test_employer_detail_template(self):
        response = self.client.get(self.url)
        self.assertTemplateUsed(response, "hiring/employer_detail.html")

    def test_employer_detail_view(self):
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Doe Company") # Company name
        self.assertContains(response, "test") # Company description
    
    def test_invalid_employer_id(self):
        response = self.client.get(reverse("employer_detail", args=[99999]))
        self.assertEqual(response.status_code, 404)
