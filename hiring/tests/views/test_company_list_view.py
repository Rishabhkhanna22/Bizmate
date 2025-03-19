from django.test import TestCase
from django.urls import reverse
from django.contrib.auth.models import User


class CompanyListViewTestCase(TestCase):
    """Test company list view."""

    fixtures = [
        'hiring/tests/fixtures/users.json',
        'hiring/tests/fixtures/job_postings.json',
        'hiring/tests/fixtures/preferences.json',
    ]

    def setUp(self):
        self.url = reverse("company_list")
        self.client.login(username="@bobsmith", password="Password123")

    def test_company_list_url(self):
        self.assertEqual(self.url, "/companies/")

    def test_company_list_template(self):
        response = self.client.get(self.url)
        self.assertTemplateUsed(response, "hiring/company_list.html")

    def test_company_list_view(self):
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Meta")
        self.assertContains(response, "Doe Company")

    def test_company_list_search(self):
        response = self.client.get(f"{self.url}?query=meta")
        self.assertContains(response, "Meta")
        self.assertNotContains(response, "Doe Company")
        response = self.client.get(f"{self.url}?query=t")
        self.assertContains(response, "Meta")
        self.assertNotContains(response, "Doe Company")

    def test_no_company_list_found(self):
        response = self.client.get(f"{self.url}?query=asdkl;fjnlkasdjflkasdjf;lkasdjfkl;jdashlfkasdjkl")
        self.assertContains(response, "No companies found.")
