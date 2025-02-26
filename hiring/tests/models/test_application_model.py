from django.core.exceptions import ValidationError
from django.test import TestCase
from django.contrib.auth.models import User
from django.db.utils import IntegrityError

from datetime import datetime
from django.utils.timezone import is_aware

from hiring.models import Jobseeker, JobPosting, Application

class ApplicationTestCase(TestCase):
    """Tests for Application model."""

    fixtures = [
        'hiring/tests/fixtures/users.json',
        'hiring/tests/fixtures/job_postings.json',
        'hiring/tests/fixtures/preferences.json',
    ]

    def setUp(self):
        self.user = User.objects.get(username="@bobsmith")
        self.user2 = User.objects.get(username="@thedon")
        self.jobseeker = Jobseeker.objects.get(user=self.user)
        self.jobseeker2 = Jobseeker.objects.get(user=self.user2)
        self.jobposting = JobPosting.objects.get(company="Facebook")
        self.jobposting2 = JobPosting.objects.get(company="Doe Company")
        self.application = Application.objects.create(jobseeker=self.jobseeker, job_posting=self.jobposting)

    def test_application_is_valid(self):
        self._assert_application_is_valid()

    def test_application_creation(self):
        self.assertEqual(self.application.jobseeker, self.jobseeker)
        self.assertEqual(self.application.job_posting, self.jobposting)
        self.assertEqual(self.application.status, "AP")
        self.assertTrue(self.application.applied_at)
        self.assertTrue(self.application.updated_at)
        
    def test_application_to_str(self):
        self.assertEqual(str(self.application), f"{self.application.jobseeker.user.username} - {self.application.job_posting.title}")
        self.application.job_posting.title = "abcde"
        self.assertEqual(str(self.application), f"{self.application.jobseeker.user.username} - abcde")

    def test_application_unique_together(self):
        with self.assertRaises(IntegrityError):
            Application.objects.create(jobseeker=self.jobseeker, job_posting=self.jobposting)

    """Jobseeker field"""

    def test_application_jobseeker_is_jobseeker(self):
        self.assertIsInstance(self.application.jobseeker, Jobseeker)

    def test_application_null_jobseeker_invalid(self):
        self.application.jobseeker = None
        self._assert_application_is_invalid()

    def test_application_bool_jobseeker_invalid(self):
        with self.assertRaises(ValueError):
            self.application.jobseeker = True

    def test_application_other_jobseeker_valid(self):
        self.application.jobseeker = self.jobseeker2 if self.application.jobseeker != self.jobseeker2 else self.jobseeker
        self._assert_application_is_valid()

    def test_application_delete_jobseeker_jobseeker_deletes_application(self):
        old_count = Application.objects.count()
        self.user.delete()
        self.assertEqual(old_count - Application.objects.count(), 1)

    """Job posting field"""

    def test_application_job_posting_is_jobposting(self):
        self.assertIsInstance(self.application.job_posting, JobPosting)

    def test_application_null_job_posting_invalid(self):
        self.application.job_posting = None
        self._assert_application_is_invalid()

    def test_application_bool_job_posting_invalid(self):
        with self.assertRaises(ValueError):
            self.application.job_posting = True

    def test_application_other_job_posting_valid(self):
        self.application.job_posting = self.jobposting2 if self.application.job_posting != self.jobposting2 else self.jobposting
        self._assert_application_is_valid()

    def test_application_delete_job_posting_jobposting_deletes_application(self):
        old_count = Application.objects.count()
        self.jobposting.delete()
        self.assertEqual(old_count - Application.objects.count(), 1)

    """Status field"""

    def test_application_status_is_text_choices(self):
        self.assertIn(self.application.status, ["AP", "UR", "IN", "OF", "RJ"])

    def test_application_null_status_invalid(self):
        self.application.status = None
        self._assert_application_is_invalid()

    def test_application_bool_status_invalid(self):
        self.application.status = True
        self._assert_application_is_invalid()

    def test_application_other_status_valid(self):
        self.application.status = "UR" if self.application.status != "UR" else "AP"
        self._assert_application_is_valid()

    def test_application_invalid_status_invalid(self):
        with self.assertRaises(ValidationError):
            self.application.status = "NA"
            self.application.full_clean()

    """Applied at field"""

    def test_application_applied_at_is_datetime(self):
        self.assertIsInstance(self.application.applied_at, datetime)
        self.assertTrue(is_aware(self.application.applied_at))

    def test_application_bool_applied_at_invalid(self):
        with self.assertRaises(TypeError):
            self.application.applied_at = True
            self.application.full_clean()

    # Will only work after setting applied_at field to noneditable
    '''
    def test_application_applied_at_auto_now_add(self):
        application = Application.objects.create(jobseeker=self.jobseeker2, job_posting=self.jobposting2)
        self.assertIsNotNone(application.applied_at)
        original_applied_at = application.applied_at
        new_datetime = datetime.now()
        application.applied_at = new_datetime
        application.save()
        application.refresh_from_db()
        self.assertEqual(application.applied_at, original_applied_at)
    '''

    """Updated at field"""

    def test_updated_at_is_datetime(self):
        self.assertIsInstance(self.application.updated_at, datetime)
        self.assertTrue(is_aware(self.application.updated_at))

    def test_application_bool_updated_at_invalid(self):
        with self.assertRaises(TypeError):
            self.application.updated_at = True
            self.application.full_clean()

    def test_application_other_updated_at_valid(self):
        self.application.updated_at = datetime.now()
        self._assert_application_is_valid()

    def test_application_updated_at_auto_now(self):
        application = Application.objects.create(jobseeker=self.jobseeker2, job_posting=self.jobposting2)
        self.assertIsNotNone(application.updated_at)
        old_updated_at = application.updated_at
        application.status = "UR" if application.status != "UR" else "AP"
        application.save()
        application.refresh_from_db()
        self.assertNotEqual(old_updated_at, application.updated_at)

    def test_application_updated_at_gte_applied_at(self):
        self.assertTrue(self.application.updated_at >= self.application.applied_at)

    """Helpers"""

    def _assert_application_is_valid(self):
        try:
            self.application.full_clean()
        except ValidationError:
            self.fail("Application should be valid")

    def _assert_application_is_invalid(self):
        with self.assertRaises(AssertionError):
            self._assert_application_is_valid()