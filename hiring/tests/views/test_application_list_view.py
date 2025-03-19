from django.test import TestCase
from django.urls import reverse


class ApplicationListViewTestCase(TestCase):
    """Test application list view for job seekers."""

    fixtures = [
        'hiring/tests/fixtures/users.json',
        'hiring/tests/fixtures/job_postings.json',
        'hiring/tests/fixtures/preferences.json',
        'hiring/tests/fixtures/applications.json',
    ]

    def setUp(self):
        self.url = reverse("application_list")
        self.client.login(username="@bobsmith", password="Password123")

    def test_application_list_url(self):
        self.assertEqual(self.url, '/applications/')

    def test_application_list_view(self):
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "hiring/application_list.html")

    def test_application_list_no_filter(self):
        response = self.client.get(self.url)
        self.assertContains(response, "Worker")
        self.assertContains(response, "Under Review")
        self.assertNotContains(response, "No applications found.")

    def test_application_list_status_filter(self):
        response = self.client.get(f"{self.url}?status=UR")
        self.assertContains(response, "Worker")
        self.assertContains(response, "Under Review")
        self.assertNotContains(response, "No applications found.")

    def test_no_applications_found(self):
        response = self.client.get(f"{self.url}?status=AP")
        self.assertContains(response, "No applications found.")
        response = self.client.get(f"{self.url}?status=ABC")
        self.assertContains(response, "No applications found.")
