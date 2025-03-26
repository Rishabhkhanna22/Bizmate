from django.test import TestCase
from django.urls import reverse
from django.contrib.auth.models import User
from hiring.models import Application, Jobseeker, JobPosting
from django.contrib.messages import get_messages


class RejectApplicationTestCase(TestCase):

    fixtures = [
        "hiring/tests/fixtures/users.json",
        "hiring/tests/fixtures/job_postings.json",
        "hiring/tests/fixtures/preferences.json",
        "hiring/tests/fixtures/applications.json",
    ]

    def setUp(self):
        self.employer = User.objects.get(username="@johndoe")
        self.jobseeker = Jobseeker.objects.get(pk=2)
        self.job = JobPosting.objects.first()

        self.application = Application.objects.create(
            jobseeker=self.jobseeker,
            job_posting=self.job,
            status=Application.Status.APPLIED
        )

        self.url = reverse("reject_application", args=[self.application.id])

    def test_reject_application_url(self):
        self.assertEqual(self.url, f'/application/{self.application.id}/reject/')

    def test_reject_application_as_employer(self):
        self.client.login(username="@johndoe", password="Password123")

        response = self.client.post(self.url, follow=True)
        self.assertRedirects(response, reverse("view_applicants"), status_code=302, target_status_code=200)

        self.application.refresh_from_db()
        self.assertEqual(self.application.status, Application.Status.REJECTED)

        messages = [msg.message for msg in get_messages(response.wsgi_request)]
        self.assertIn("Application has been rejected.", messages)

    def test_reject_application_not_logged_in(self):
        self.client.logout()
        response = self.client.post(self.url, follow=True)
        expected_redirect_url = f"{reverse('sign_in')}?next={self.url}"
        self.assertRedirects(response, expected_redirect_url, status_code=302, target_status_code=200)

    def test_reject_application_not_existing(self):
        self.client.login(username="@johndoe", password="Password123")
        invalid_url = reverse("reject_application", args=[99999])
        response = self.client.post(invalid_url)
        self.assertEqual(response.status_code, 404)

    def test_reject_application_not_belonging_to_employer(self):
        self.client.login(username="@zuck", password="Password123")
        response = self.client.post(self.url)
        self.assertEqual(response.status_code, 404)

