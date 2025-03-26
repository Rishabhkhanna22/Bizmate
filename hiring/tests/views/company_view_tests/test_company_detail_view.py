from django.test import TestCase
from django.urls import reverse
from django.contrib.auth.models import User


class CompanyDetailViewTestCase(TestCase):
    """Test company detail view."""

    fixtures = [
        'hiring/tests/fixtures/users.json',
        'hiring/tests/fixtures/job_postings.json',
        'hiring/tests/fixtures/preferences.json',
    ]

    def setUp(self):
        self.url = reverse("company_detail", args=[1])
        self.client.login(username="@bobsmith", password="Password123")

    def test_company_detail_url(self):
        self.assertEqual(self.url, "/company/1/")

    def test_company_detail_template(self):
        response = self.client.get(self.url)
        self.assertTemplateUsed(response, "hiring/company_detail.html")

    def test_company_detail_view(self):
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Doe Company")
        self.assertNotContains(response, "Meta")
