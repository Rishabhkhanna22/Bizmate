from django.test import TestCase
from django.contrib.auth.models import User
from hiring.models import (
    Jobseeker,
    Employer,
    DaysOfWeek,
    RemoteOptions,
    JobTypes,
    Job,
    Application,
)


class JobseekerModelTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username="jobseeker1", password="password123"
        )
        self.jobseeker = Jobseeker.objects.create(user=self.user, name="John Doe")

    def test_jobseeker_creation(self):
        self.assertEqual(self.jobseeker.user.username, "jobseeker1")
        self.assertEqual(self.jobseeker.name, "John Doe")

    def test_jobseeker_str(self):
        str(self.jobseeker)
        self.assertEqual(str(self.jobseeker), "John Doe")


class EmployerModelTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username="employer1", password="password123"
        )
        self.employer = Employer.objects.create(user=self.user, name="Tech Corp")

    def test_employer_creation(self):
        self.assertEqual(self.employer.user.username, "employer1")
        self.assertEqual(self.employer.name, "Tech Corp")

    def test_save_jobseeker(self):
        jobseeker_user = User.objects.create_user(
            username="jobseeker2", password="password123"
        )
        jobseeker = Jobseeker.objects.create(user=jobseeker_user, name="Jane Doe")

        self.employer.saved_jobseekers.add(jobseeker)
        self.assertIn(jobseeker, self.employer.saved_jobseekers.all())


class DaysOfWeekModelTest(TestCase):
    def test_days_of_week_creation(self):
        monday = DaysOfWeek.objects.create(day="MO")
        self.assertEqual(monday.day, "MO")


class RemoteOptionsModelTest(TestCase):
    def test_remote_option_creation(self):
        remote = RemoteOptions.objects.create(choice="R")
        self.assertEqual(remote.choice, "R")


class JobTypesModelTest(TestCase):
    def test_job_type_creation(self):
        job_type = JobTypes.objects.create(name="FT")
        self.assertEqual(job_type.name, "FT")


class JobModelTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username="employer", password="password123"
        )
        self.job = Job.objects.create(
            title="Software Engineer",
            company="Tech Corp",
            description="Develop software applications.",
            sector="IT",
            location="New York",
            postcode="10001",
            salary_format="Y",
            salary=120000,
            created_by=self.user,
        )

    def test_job_creation(self):
        self.assertEqual(self.job.title, "Software Engineer")
        self.assertEqual(self.job.company, "Tech Corp")
        self.assertEqual(self.job.salary, 120000)
        self.assertTrue(self.job.application_is_open)

    def test_job_types_relation(self):
        full_time = JobTypes.objects.create(name="FT")
        self.job.job_types.add(full_time)
        self.assertIn(full_time, self.job.job_types.all())

    def test_remote_options_relation(self):
        remote = RemoteOptions.objects.create(choice="R")
        self.job.remote_options.add(remote)
        self.assertIn(remote, self.job.remote_options.all())

    def test_days_of_week_relation(self):
        monday = DaysOfWeek.objects.create(day="MO")
        self.job.days_of_week.add(monday)
        self.assertIn(monday, self.job.days_of_week.all())


class ApplicationModelTest(TestCase):
    def setUp(self):
        self.employer_user = User.objects.create_user(
            username="employer", password="password123"
        )
        self.jobseeker_user = User.objects.create_user(
            username="jobseeker", password="password123"
        )
        self.job = Job.objects.create(
            title="Software Engineer",
            company="Tech Corp",
            description="Develop software applications.",
            sector="IT",
            location="New York",
            postcode="10001",
            salary_format="Y",
            salary=120000,
            created_by=self.employer_user,
        )
        self.application = Application.objects.create(
            job=self.job, applicant=self.jobseeker_user, status="P"
        )

    def test_application_creation(self):
        self.assertEqual(self.application.job.title, "Software Engineer")
        self.assertEqual(self.application.applicant.username, "jobseeker")
        self.assertEqual(self.application.status, "P")

    def test_application_status_update(self):
        self.application.status = "A"
        self.application.save()
        self.assertEqual(self.application.status, "A")
