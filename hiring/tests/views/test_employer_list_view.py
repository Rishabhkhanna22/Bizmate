from django.test import TestCase
from django.urls import reverse
from django.contrib.auth.models import User


class EmployerListViewTestCase(TestCase):
    """Test employer list view."""

    fixtures = [
        'hiring/tests/fixtures/users.json',
        'hiring/tests/fixtures/job_postings.json',
        'hiring/tests/fixtures/preferences.json',
    ]

    def setUp(self):
        self.url = reverse("employer_list")
        self.client.login(username="@bobsmith", password="Password123")

    def test_employer_list_url(self):
        self.assertEqual(self.url, "/employers/")

    def test_employer_list_template(self):
        response = self.client.get(self.url)
        self.assertTemplateUsed(response, "employer_list.html")

    def test_employer_list_view(self):
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Meta")
        self.assertContains(response, "Doe Company")

    def test_employer_list_search(self):
        response = self.client.get(f"{self.url}?company_name=meta")
        self.assertContains(response, "Meta")
        self.assertNotContains(response, "Doe Company")
        response = self.client.get(f"{self.url}?company_name=t")
        self.assertContains(response, "Meta")
        self.assertNotContains(response, "Doe Company")

    def test_no_employer_list_found(self):
        response = self.client.get(f"{self.url}?company_name=asdkl;fjnlkasdjflkasdjf;lkasdjfkl;jdashlfkasdjkl")
        self.assertContains(response, "No employers found.")
