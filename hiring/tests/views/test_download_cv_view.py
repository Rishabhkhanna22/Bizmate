import re
from django.test import TestCase
from django.urls import reverse
from django.contrib.auth.models import User
from hiring.models import Jobseeker
from django.core.files.uploadedfile import SimpleUploadedFile

class DownloadCVTestCase(TestCase):

    fixtures = [
        'hiring/tests/fixtures/users.json',
        'hiring/tests/fixtures/preferences.json',
    ]

    def setUp(self):
        self.client.login(username="@bobsmith", password="Password123")
        self.jobseeker = Jobseeker.objects.first()
        self.url = reverse('download_cv')

    def test_download_cv_url(self):
        self.assertEqual(self.url, '/download_cv/')

    def test_get_download_cv_not_logged_in(self):
        self.client.logout()
        response = self.client.get(self.url, follow=True)
        expected_redirect_url = f'{reverse('sign_in')}?next=/download_cv/'
        self.assertRedirects(response, expected_redirect_url, status_code=302, target_status_code=200)

    def test_get_download_cv_as_employer(self):
        self.client.logout()
        self.client.login(username="@johndoe", password="Password123")
        response = self.client.get(self.url, follow=True)
        expected_redirect_url = reverse('home')
        self.assertRedirects(response, expected_redirect_url, status_code=302, target_status_code=200)

    def test_jobseeker_download_cv(self):
        self.jobseeker.cv_file = SimpleUploadedFile("resume.pdf", b"dummy content", content_type="application/pdf")
        self.jobseeker.save()

        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)

        content_disposition = response['Content-Disposition']
        filename_match = re.search(r'filename="(.+)"', content_disposition)
        self.assertIsNotNone(filename_match, "Filename not found in Content-Disposition header")
        downloaded_filename = filename_match.group(1)
        self.assertTrue(downloaded_filename.endswith('.pdf'))
        self.jobseeker.cv_file.delete()

    def test_download_cv_no_file(self):
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 404)
        self.assertContains(response, "No CV uploaded", status_code=404)
