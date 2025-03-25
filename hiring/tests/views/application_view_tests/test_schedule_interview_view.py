from django.test import TestCase
from django.urls import reverse
from django.contrib.auth.models import User
from hiring.models import Application, Jobseeker, JobPosting
from django.contrib.messages import get_messages


class ScheduleInterviewTestCase(TestCase):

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

        self.url = reverse("schedule_interview", args=[self.application.id])

        self.valid_form_data = {
            "interview_date": "2025-01-01",
            "interview_time": "14:30",
            "interview_location": "123 Fake St",
        }

    def test_schedule_interview_url(self):
        expected_url = reverse("schedule_interview", args=[self.application.id])
        self.assertEqual(self.url, expected_url)

    def test_get_schedule_interview_as_employer(self):
        self.client.login(username="@johndoe", password="Password123")

        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "schedule_interview.html")

        self.assertIn("application", response.context)
        self.assertEqual(response.context["application"], self.application)

    def test_schedule_interview_with_valid_data(self):
        self.client.login(username="@johndoe", password="Password123")

        response = self.client.post(self.url, self.valid_form_data, follow=True)
        self.assertRedirects(response, reverse("view_applicants"), status_code=302, target_status_code=200)

        self.application.refresh_from_db()
        self.assertEqual(self.application.status, Application.Status.INTERVIEW)
        self.assertEqual(self.application.interview_date.strftime("%Y-%m-%d"), "2025-01-01")
        self.assertEqual(self.application.interview_time.strftime("%H:%M"), "14:30")
        self.assertEqual(self.application.interview_location, "123 Fake St")

        messages = [msg.message for msg in get_messages(response.wsgi_request)]
        self.assertIn("Interview scheduled successfully.", messages)

    def test_schedule_interview_missing_date(self):
        self.client.login(username="@johndoe", password="Password123")
        invalid_data = self.valid_form_data.copy()
        invalid_data.pop("interview_date")

        response = self.client.post(self.url, invalid_data, follow=True)
        self.assertEqual(response.status_code, 200)

        messages = [msg.message for msg in get_messages(response.wsgi_request)]
        self.assertIn("You must provide a date and time for the interview.", messages)

        self.application.refresh_from_db()
        self.assertNotEqual(self.application.status, Application.Status.INTERVIEW)

    def test_schedule_interview_missing_time(self):
        self.client.login(username="@johndoe", password="Password123")
        invalid_data = self.valid_form_data.copy()
        invalid_data.pop("interview_time")

        response = self.client.post(self.url, invalid_data, follow=True)
        self.assertEqual(response.status_code, 200)

        messages = [msg.message for msg in get_messages(response.wsgi_request)]
        self.assertIn("You must provide a date and time for the interview.", messages)

        self.application.refresh_from_db()
        self.assertNotEqual(self.application.status, Application.Status.INTERVIEW)

    def test_schedule_interview_missing_location_and_link(self):
        self.client.login(username="@johndoe", password="Password123")
        invalid_data = self.valid_form_data.copy()
        invalid_data["interview_location"] = ""
        invalid_data["interview_link"] = ""

        response = self.client.post(self.url, invalid_data, follow=True)
        self.assertEqual(response.status_code, 200)

        messages = [msg.message for msg in get_messages(response.wsgi_request)]
        self.assertIn("You must enter either a video link or a location.", messages)

        self.application.refresh_from_db()
        self.assertNotEqual(self.application.status, Application.Status.INTERVIEW)

    def test_schedule_interview_not_logged_in(self):
        self.client.logout()
        response = self.client.post(self.url, self.valid_form_data, follow=True)
        expected_redirect_url = f"{reverse('sign_in')}?next={self.url}"
        self.assertRedirects(response, expected_redirect_url, status_code=302, target_status_code=200)

    def test_schedule_interview_as_not_employer(self):
        self.client.logout()
        self.client.login(username="@bobsmith", password="Password123")

        response = self.client.post(self.url, self.valid_form_data, follow=True)
        expected_redirect_url = reverse("home")
        self.assertRedirects(response, expected_redirect_url, status_code=302, target_status_code=200)

    def test_schedule_interview_not_existing(self):
        self.client.login(username="@johndoe", password="Password123")
        invalid_url = reverse("schedule_interview", args=[99999])
        response = self.client.post(invalid_url)
        self.assertEqual(response.status_code, 404)
