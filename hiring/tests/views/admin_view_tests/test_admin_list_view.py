from django.test import TestCase
from django.urls import reverse


class AdminListViewTestCase(TestCase):
    """Test Admin list view."""

    fixtures = [
        'hiring/tests/fixtures/users.json',
        'hiring/tests/fixtures/job_postings.json',
        'hiring/tests/fixtures/preferences.json',
    ]

    def setUp(self):
        self.url = reverse("admin_list")
        self.client.login(username="@admin", password="Password123")

    def test_admin_list_url(self):
        self.assertEqual(self.url, "/admins/")

    def test_admin_list_template(self):
        response = self.client.get(self.url)
        self.assertTemplateUsed(response, "admin_list.html")

    def test_admin_list_view(self):
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Admin")

    def test_admin_list_search(self):
        response = self.client.get(f"{self.url}?query=admin")
        self.assertContains(response, "Admin User")
        response = self.client.get(f"{self.url}?query=d")
        self.assertContains(response, "Admin User")
        response = self.client.get(f"{self.url}?query=q")
        self.assertNotContains(response, "Admin User")

    def test_no_admin_list_found(self):
        response = self.client.get(f"{self.url}?query=asdkl;fjnlkasdjflkasdjf;lkasdjfkl;jdashlfkasdjkl")
        self.assertContains(response, "No admins found.")
