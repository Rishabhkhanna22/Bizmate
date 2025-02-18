from django.test import TestCase
from django.contrib.auth.models import User
from hiring.models import Jobseeker, JobPosting, Application
from django.db.utils import IntegrityError
from datetime import datetime
from django.utils.timezone import is_aware

class ApplicationModelTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="jobseeker", password="pw")
        self.jobseeker = Jobseeker.objects.create(user=self.user, first_name="job", last_name="seeker")
        self.employer_user = User.objects.create_user(username="employer", password="pw")
        self.job_posting = JobPosting.objects.create(title="Job", description="des", company_name="company", location="here", minimum_criteria="/", desirable_criteria="//", posted_by=self.employer_user)

    def test_application_creation(self):
        application = Application.objects.create(jobseeker=self.jobseeker, job_posting=self.job_posting)
        self.assertEqual(application.jobseeker, self.jobseeker)
        self.assertEqual(application.job_posting, self.job_posting)
        self.assertEqual(application.status, "AP")
        self.assertTrue(application.applied_at)
        self.assertTrue(application.updated_at)
        self.assertEqual(str(application), f"{self.jobseeker.user.username} - {self.job_posting.title}")

    def test_application_unique_together_constraint(self):
        Application.objects.create(jobseeker=self.jobseeker, job_posting=self.job_posting)
        with self.assertRaises(Exception):
            Application.objects.create(jobseeker=self.jobseeker, job_posting=self.job_posting)

    def test_application_with_different_status(self):
        valid_statuses = ["AP", "UR", "IN", "OF", "RJ"]
        for status in valid_statuses:
            application = Application.objects.create(jobseeker=self.jobseeker, job_posting=self.job_posting, status=status)
            self.assertEqual(application.status, status)
            application.delete()

    def test_application_missing_jobseeker(self):
        with self.assertRaises(IntegrityError):
            Application.objects.create(job_posting=self.job_posting)

    def test_application_missing_job_posting(self):
        with self.assertRaises(IntegrityError):
            Application.objects.create(jobseeker=self.jobseeker)

    def test_jobseeker_is_instance_of_jobseeker(self):
        application = Application.objects.create(jobseeker=self.jobseeker, job_posting=self.job_posting)
        self.assertIsInstance(application.jobseeker, Jobseeker)

    def test_job_posting_is_instance_of_job_posting(self):
        application = Application.objects.create(jobseeker=self.jobseeker, job_posting=self.job_posting)
        self.assertIsInstance(application.job_posting, JobPosting)

    def test_applied_at_is_datetime(self):
        application = Application.objects.create(jobseeker=self.jobseeker, job_posting=self.job_posting)
        self.assertIsInstance(application.applied_at, datetime)
        self.assertTrue(is_aware(application.applied_at))

    def test_updated_at_is_datetime(self):
        application = Application.objects.create(jobseeker=self.jobseeker, job_posting=self.job_posting)
        self.assertIsInstance(application.updated_at, datetime)
        self.assertTrue(is_aware(application.updated_at))

    def test_application_updated_at(self):
        application = Application.objects.create(jobseeker=self.jobseeker, job_posting=self.job_posting)
        application.status = "UR"
        application.save()
        self.assertNotEqual(application.applied_at, application.updated_at)