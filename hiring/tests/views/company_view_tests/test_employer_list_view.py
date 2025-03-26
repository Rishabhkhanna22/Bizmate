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
        self.assertTemplateUsed(response, "hiring/employer_list.html")

    def test_employer_list_view(self):
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Meta")
        self.assertContains(response, "Doe Company")

    def test_employer_list_search(self):
        response = self.client.get(f"{self.url}?query=meta")
        self.assertContains(response, "Meta")
        self.assertNotContains(response, "Doe Company")
        response = self.client.get(f"{self.url}?query=t")
        self.assertContains(response, "Meta")
        self.assertNotContains(response, "Doe Company")

    def test_no_employer_list_found(self):
        response = self.client.get(f"{self.url}?query=asdkl;fjnlkasdjflkasdjf;lkasdjfkl;jdashlfkasdjkl")
        self.assertContains(response, "No employers found.")

    def test_employer_accessing_employer_list_view(self):
        self.client.logout()
        self.client.login(username="@james", password="Password123")
        response = self.client.get(self.url)
        self.assertContains(response, User.objects.get(username="@zuck").get_full_name())
        self.assertContains(response, User.objects.get(username="@james").get_full_name())
        self.assertNotContains(response, User.objects.get(username="@bobsmith").get_full_name())
        self.assertNotContains(response, 'Remove</button>')
        self.assertFalse(response.context["is_manager"])

    def test_employer_manager_accessing_employer_list_view(self):
        self.client.logout()
        self.client.login(username="@zuck", password="Password123")
        response = self.client.get(self.url)
        self.assertContains(response, User.objects.get(username="@zuck").get_full_name())
        self.assertContains(response, User.objects.get(username="@james").get_full_name())
        self.assertNotContains(response, User.objects.get(username="@johndoe").get_full_name())
        self.assertContains(response, 'Remove</button>')
        self.assertTrue(response.context["is_manager"])