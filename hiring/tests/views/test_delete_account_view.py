from django.test import TestCase
from django.urls import reverse
from django.conf import settings
from django.contrib.auth.models import User

from hiring.models import Jobseeker, Employer, Application, JobPosting

class DeleteAccountViewTestCase(TestCase):
    """Test dashboard view."""

    fixtures = [
        'hiring/tests/fixtures/users.json',
        'hiring/tests/fixtures/job_postings.json',
        'hiring/tests/fixtures/preferences.json'
    ]

    def setUp(self):
        self.url = reverse('delete_account')

    def test_delete_account_url(self):
        self.assertEqual(self.url, '/delete_account/')

    def test_delete_account_view_unauthenticated_redirects(self):
        response = self.client.get(self.url, follow=True)
        self.assertRedirects(response, f"{settings.LOGIN_URL}?next={self.url}", status_code=302, target_status_code=200)

    def test_get_delete_account_view_as_jobseeker_redirects(self):
        self.client.login(username="@bobsmith", password="Password123")
        response = self.client.get(self.url, follow=True)
        self.assertRedirects(response, reverse("profile"), status_code=302, target_status_code=200)

    def test_get_delete_account_view_as_employer_redirects(self):
        self.client.login(username="@johndoe", password="Password123")
        response = self.client.get(self.url, follow=True)
        self.assertRedirects(response, reverse("profile"), status_code=302, target_status_code=200)

    def test_get_delete_account_view_as_admin_redirects(self):
        self.client.login(username="@admin", password="Password123")
        response = self.client.get(f'{self.url}?user_id=1', follow=True)
        self.assertRedirects(response, reverse("admin_dashboard"), status_code=302, target_status_code=200)

    def test_post_delete_account_view_as_jobseeker_redirects(self):
        self.client.login(username="@bobsmith", password="Password123")
        before_count = Jobseeker.objects.count()
        user_before_count = User.objects.count()
        
        response = self.client.post(self.url, follow=True)
        self.assertRedirects(response, reverse("landing"), status_code=302, target_status_code=200)
        after_count = Jobseeker.objects.count()
        user_after_count = User.objects.count()

        self.assertEqual(after_count + 1, before_count)
        self.assertEqual(user_after_count + 1, user_before_count)

    def test_post_delete_account_view_as_employer_redirects(self):
        self.client.login(username="@johndoe", password="Password123")
        before_count = Employer.objects.count()
        user_before_count = User.objects.count()

        response = self.client.post(self.url, follow=True)
        self.assertRedirects(response, reverse("landing"), status_code=302, target_status_code=200)
        after_count = Employer.objects.count()
        user_after_count = User.objects.count()

        self.assertEqual(after_count + 1, before_count)
        self.assertEqual(user_after_count + 1, user_before_count)

    def test_post_delete_account_view_as_admin_redirects(self):
        self.client.login(username="@admin", password="Password123")
        before_count = User.objects.count()
        
        response = self.client.post(self.url, follow=True)
        self.assertRedirects(response, reverse("landing"), status_code=302, target_status_code=200)
        after_count = User.objects.count()

        self.assertEqual(after_count + 1, before_count)
