from django.test import TestCase
from django.urls import reverse
from django.conf import settings
from django.contrib.auth.models import User


class UserIsJobseekerMixinTestCase(TestCase):
    """Test UserIsJobseekerMixin used in CBVs for checking if user is job seeker."""

    fixtures = [
        'hiring/tests/fixtures/users.json',
        'hiring/tests/fixtures/job_postings.json',
        'hiring/tests/fixtures/preferences.json',
    ]

    def setUp(self):
        self.url = reverse("view_favourites") # View that uses UserIsJobseekerMixin

    def test_jobseeker_can_access_view(self):
        self.client.login(username="@bobsmith", password="Password123")
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)

    def test_employer_cannot_access_view(self):
        self.client.login(username="@johndoe", password="Password123")
        response = self.client.get(self.url, follow=True)
        self.assertRedirects(response, reverse("home"), status_code=302, target_status_code=200)

    def test_unauthenticated_user_cannot_access_view(self):
        response = self.client.get(self.url, follow=True)
        self.assertRedirects(response, f"{settings.LOGIN_URL}?next={self.url}", status_code=302, target_status_code=200)


class UserIsNotJobseekerMixinTestCase(TestCase):
    """Test UserIsNotJobseekerMixin used in CBVs for checking if user is not job seeker."""

    fixtures = [
        'hiring/tests/fixtures/users.json',
        'hiring/tests/fixtures/job_postings.json',
        'hiring/tests/fixtures/preferences.json',
    ]

    def setUp(self):
        self.url = reverse("search_jobseeker") # View that uses UserIsNotJobseekerMixin

    def test_jobseeker_cannot_access_view(self):
        self.client.login(username="@bobsmith", password="Password123")
        response = self.client.get(self.url, follow=True)
        self.assertRedirects(response, reverse("home"), status_code=302, target_status_code=200)

    def test_employer_can_access_view(self):
        self.client.login(username="@johndoe", password="Password123")
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)

    def test_unauthenticated_user_cannot_access_view(self):
        response = self.client.get(self.url, follow=True)
        expected_redirect_url = f"{settings.LOGIN_URL}?next={self.url}"
        self.assertRedirects(response, expected_redirect_url, status_code=302, target_status_code=200)


class UserIsEmployerMixinTestCase(TestCase):
    """Test UserIsEmployerMixin used in CBVs for checking if user is employer."""

    fixtures = [
        'hiring/tests/fixtures/users.json',
        'hiring/tests/fixtures/job_postings.json',
        'hiring/tests/fixtures/preferences.json',
    ]

    def setUp(self):
        self.url = reverse("list_employer_jobs") # View that uses UserIsEmployerMixin

    def test_jobseeker_cannot_access_view(self):
        self.client.login(username="@bobsmith", password="Password123")
        response = self.client.get(self.url, follow=True)
        self.assertRedirects(response, reverse("home"), status_code=302, target_status_code=200)

    def test_employer_can_access_view(self):
        self.client.login(username="@johndoe", password="Password123")
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)

    def test_unauthenticated_user_cannot_access_view(self):
        response = self.client.get(self.url, follow=True)
        self.assertRedirects(response, f"{settings.LOGIN_URL}?next={self.url}", status_code=302, target_status_code=200)


class UserIsNotEmployerMixinTestCase(TestCase):
    """Test UserIsNotEmployerMixin used in CBVs for checking if user is not employer."""

    fixtures = [
        'hiring/tests/fixtures/users.json',
        'hiring/tests/fixtures/job_postings.json',
        'hiring/tests/fixtures/preferences.json',
    ]

    def setUp(self):
        self.url = reverse("employer_detail", args=[1]) # View that uses UserIsNotEmployerMixin

    def test_jobseeker_can_access_view(self):
        self.client.login(username="@bobsmith", password="Password123")
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)

    def test_employer_can_access_view(self):
        self.client.login(username="@johndoe", password="Password123")
        response = self.client.get(self.url, follow=True)
        self.assertRedirects(response, reverse("home"), status_code=302, target_status_code=200)

    def test_unauthenticated_user_cannot_access_view(self):
        response = self.client.get(self.url, follow=True)
        expected_redirect_url = f"{settings.LOGIN_URL}?next={self.url}"
        self.assertRedirects(response, expected_redirect_url, status_code=302, target_status_code=200)


class UserIsAdminMixinTestCase(TestCase):
    """Test UserIsAdminMixin used in CBVs for checking if user is an admin."""

    fixtures = [
        'hiring/tests/fixtures/users.json',
        'hiring/tests/fixtures/job_postings.json',
        'hiring/tests/fixtures/preferences.json',
    ]

    def setUp(self):
        self.url = reverse("activity_log")  # View that uses UserIsAdminMixin

    def test_admin_can_access_view(self):
        self.client.login(username="@admin", password="Password123")
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)

    def test_non_admin_cannot_access_view(self):
        self.client.login(username="@johndoe", password="Password123")
        response = self.client.get(self.url, follow=True)
        self.assertRedirects(response, reverse("home"), status_code=302, target_status_code=200)

    def test_unauthenticated_user_cannot_access_view(self):
        response = self.client.get(self.url, follow=True)
        self.assertRedirects(response, f"{settings.LOGIN_URL}?next={self.url}", status_code=302, target_status_code=200)