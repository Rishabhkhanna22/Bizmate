from django.test import TestCase
from django.contrib.auth.models import User
from hiring.models import Application, Jobseeker, JobPosting

class ApplicationTests(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(username="jobseeker1", password="pw")
        self.jobseeker = Jobseeker.objects.create(user=self.user, first_name="job", last_name="seeker")

        self.job_posting = JobPosting.objects.create(
            title="test",
            description="test",
            company_name="test",
            location="test",
            minimum_criteria="test",
            desirable_criteria="test",
            posted_by=self.user
        )

        self.application = Application.objects.create(
            jobseeker=self.jobseeker,
            job_posting=self.job_posting,
            status=Application.Status.APPLIED
        )

    def test_application_retrieval_for_jobseeker(self):
        self.client.login(username="jobseeker1", password="pw")
        response = self.client.get("/dashboard/")
        self.assertContains(response, "Applied")