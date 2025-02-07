from django.test import TestCase
from django.contrib.auth.models import User
from hiring.models import Job, Application
from django.utils.timezone import now

class ApplicationModelTest(TestCase):
    
    def setUp(self):
        self.user = User.objects.create_user(username="testuser", password="password")
        self.job = Job.objects.create(title="Test Job", description="Job Description", created_by=self.user)
    
    def test_create_application(self):
        application = Application.objects.create(
            job=self.job,
            applicant=self.user,
            resume=None,
            cover_letter="I am a great fit for this job."
        )
        self.assertEqual(application.job, self.job)
        self.assertEqual(application.applicant, self.user)
        self.assertEqual(application.status, 'P')
        self.assertEqual(application.cover_letter, "I am a great fit for this job.")
    
    def test_application_status_choices(self):
        application = Application.objects.create(
            job=self.job,
            applicant=self.user,
            status='A'
        )
        self.assertEqual(application.status, 'A')
        with self.assertRaises(ValueError):
            Application.objects.create(job=self.job, applicant=self.user, status='X')
    
    def test_application_resume(self):
        application = Application.objects.create(
            job=self.job,
            applicant=self.user,
            resume=None
        )
        self.assertIsNone(application.resume)
    
    def test_application_cover_letter(self):
        application = Application.objects.create(
            job=self.job,
            applicant=self.user,
            cover_letter="Cover letter text"
        )
        self.assertEqual(application.cover_letter, "Cover letter text")
    
    def test_application_foreign_keys(self):
        application = Application.objects.create(
            job=self.job,
            applicant=self.user
        )
        self.assertEqual(application.job, self.job)
        self.assertEqual(application.applicant, self.user)
    
    def test_delete_job_cascade(self):
        application = Application.objects.create(
            job=self.job,
            applicant=self.user
        )
        self.assertEqual(Application.objects.count(), 1)
        self.job.delete()
        self.assertEqual(Application.objects.count(), 0)
    
    def test_application_creation_without_resume(self):
        application = Application.objects.create(
            job=self.job,
            applicant=self.user
        )
        self.assertIsNone(application.resume)
    
    def test_application_default_status(self):
        application = Application.objects.create(
            job=self.job,
            applicant=self.user
        )
        self.assertEqual(application.status, 'P')
    
    def test_application_str_method(self):
        application = Application.objects.create(
            job=self.job,
            applicant=self.user
        )
        self.assertEqual(str(application), f"Application for {self.job.title} by {self.user.username}")
    
    def test_application_ordering(self):
        app1 = Application.objects.create(job=self.job, applicant=self.user, applied_at=now())
        app2 = Application.objects.create(job=self.job, applicant=self.user, applied_at=now())
        applications = Application.objects.all()
        self.assertEqual(applications[0], app2)  # Newest first
        self.assertEqual(applications[1], app1)
    
    def test_application_blank_cover_letter(self):
        application = Application.objects.create(job=self.job, applicant=self.user, cover_letter="")
        self.assertEqual(application.cover_letter, "")
    
    def test_application_blank_status(self):
        application = Application.objects.create(job=self.job, applicant=self.user)
        self.assertEqual(application.status, 'P')  # Default value applied
