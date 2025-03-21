from django.test import TestCase
from django.urls import reverse
from django.contrib.auth.models import User
from django.utils.timezone import now
from hiring.models import JobPosting, Application, Jobseeker, Sector, Availability, Location, Education
from hiring.forms import JobseekerProfileForm

class ApplyForJobTestCase(TestCase):

    fixtures = [
        'hiring/tests/fixtures/users.json',
        'hiring/tests/fixtures/job_postings.json',
        'hiring/tests/fixtures/preferences.json'
    ]

    def setUp(self):
        self.jobseeker = Jobseeker.objects.get(user__username="@bobsmith")
        self.job = JobPosting.objects.first()
        self.client.login(username="@bobsmith", password="Password123")

        self.form_input = {
            "first_name": "Bob",
            "last_name": "Smith",
            "email": "bob@example.com",
            "phone_number": "1234567890",
            "sector": Sector.objects.get(pk=1).pk,
            "availability": Availability.objects.get(pk=1).pk,
            "location": Location.objects.get(pk=1).pk,
            "highest_education_achieved": Education.objects.get(pk=1).pk,
            "highschool_name": "Fake High",
            "highschool_start_date": "2015-09-01",
            "highschool_end_date": "2019-06-30",
            "highschool_grades": "English - A, Maths - B",
            "university_name": "KCL",
            "university_degree": "BSc Computing",
            "university_start_date": "2019-09-01",
            "university_end_date": "2023-06-30",
            "university_grade": "1st",
            "experience": "Worked as a coder",
            "skills": "Python, Django",
            "aditional_information": "Looking for a job",
            "cv_file": "",
        }

        self.url = reverse('apply_for_job', args=[self.job.pk])

    def test_apply_for_job_url(self):
        self.assertEqual(self.url, f'/jobs/{self.job.pk}/apply/')

    def test_get_apply_for_job_not_logged_in(self):
        self.client.logout()
        response = self.client.get(self.url, follow=True)
        expected_redirect_url = f"{reverse('login')}?next={self.url}"
        self.assertRedirects(response, expected_redirect_url)

    def test_get_apply_for_job_as_non_jobseeker(self):
        self.client.logout()
        self.client.login(username="@johndoe", password="Password123")

        response = self.client.get(self.url, follow=True)
        expected_redirect_url = reverse('dashboard')
        self.assertRedirects(response, expected_redirect_url)

    def test_get_apply_for_job_as_jobseeker(self):
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
        self.assertIn("profile_form", response.context)
        form = response.context["profile_form"]
        self.assertIsInstance(form, JobseekerProfileForm)
        self.assertFalse(form.is_bound)

    def test_post_apply_for_job_as_jobseeker(self):
        before_count = Application.objects.count()

        response = self.client.post(self.url, self.form_input, follow=True)
        expected_redirect_url = reverse('job_detail', args=[self.job.pk])
        self.assertRedirects(response, expected_redirect_url)

        after_count = Application.objects.count()
        self.assertEqual(before_count + 1, after_count)

        application = Application.objects.get(jobseeker=self.jobseeker, job_posting=self.job)
        self.assertEqual(application.status, "AP")

    def test_apply_for_job_already_applied(self):
        Application.objects.create(jobseeker=self.jobseeker, job_posting=self.job, applied_at=now(), status="AP")

        before_count = Application.objects.count()
        response = self.client.get(self.url, follow=True)
        expected_redirect_url = reverse('job_detail', args=[self.job.pk])
        self.assertRedirects(response, expected_redirect_url)

        after_count = Application.objects.count()
        self.assertEqual(before_count, after_count)

    def test_apply_for_non_existent_job(self):
        invalid_url = reverse('apply_for_job', args=[99999])
        response = self.client.get(invalid_url)
        self.assertEqual(response.status_code, 404)
