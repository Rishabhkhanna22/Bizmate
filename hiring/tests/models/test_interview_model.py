from django.core.exceptions import ValidationError
from django.test import TestCase
from django.contrib.auth.models import User
from django.utils import timezone
from datetime import datetime

from hiring.models import Employer, InterviewSlot, Jobseeker, Interview

class InterviewTestCase(TestCase):
    """Tests for JobPosting model."""

    fixtures = [
        'hiring/tests/fixtures/users.json',
        'hiring/tests/fixtures/job_postings.json',
        'hiring/tests/fixtures/preferences.json',
    ]

    def setUp(self):
        self.employer = Employer.objects.first()
        self.jobseeker = Jobseeker.objects.first()
        self.interview_slot = InterviewSlot.objects.create(
            recruiter=self.employer,
            date=timezone.now(),
            time=timezone.now()
        )
        self.interview = Interview.objects.create(
            jobseeker=self.jobseeker,
            employer=self.employer,
            slot=self.interview_slot,
            scheduled_time=timezone.now()
        )

    def test_valid_interview_models_are_valid(self):
        self._assert_interview_models_are_valid()

    def test_interview_slot_to_str(self):
        self.assertEqual(str(self.interview_slot), f'{self.employer.company_name} - {self.interview_slot.date} {self.interview_slot.time}')

    def test_interview_to_str(self):
        self.assertEqual(str(self.interview), f'Interview for {self.jobseeker.user.username} with {self.employer.company_name} on {self.interview.scheduled_time}')

    """Title field"""

    def test_interview_slot_fields(self):
        self.assertIsInstance(self.interview_slot.recruiter, Employer)
        self.assertIsInstance(self.interview_slot.available, bool)
        self.assertIsInstance(self.interview_slot.date, datetime)
        self.assertIsInstance(self.interview_slot.time, datetime)

    def test_interview_fields(self):
        self.assertIsInstance(self.interview.jobseeker, Jobseeker)
        self.assertIsInstance(self.interview.employer, Employer)
        self.assertIsInstance(self.interview.slot, InterviewSlot)
        self.assertIsInstance(self.interview.scheduled_time, datetime)
        self.assertIsInstance(self.interview.status, str)

    def test_interview_slot_date_null_invalid(self):
        self.interview_slot.date = None
        self._assert_interview_models_are_invalid()

    def test_interview_slot_date_blank_invalid(self):
        self.interview_slot.date = ""
        self._assert_interview_models_are_invalid()

    def test_interview_slot_date_string_invalid(self):
        self.interview_slot.date = "Date"
        self._assert_interview_models_are_invalid()

    def test_interview_slot_time_null_invalid(self):
        self.interview_slot.time = None
        self._assert_interview_models_are_invalid()

    def test_interview_slot_time_blank_invalid(self):
        self.interview_slot.time = ""
        self._assert_interview_models_are_invalid()

    def test_interview_slot_time_string_invalid(self):
        self.interview_slot.time = "Time"
        self._assert_interview_models_are_invalid()

    def test_interview_slot_recruiter_null_invalid(self):
        self.interview_slot.recruiter = None
        self._assert_interview_models_are_invalid()

    def test_interview_slot_available_null_invalid(self):
        self.interview_slot.available = None
        self._assert_interview_models_are_invalid()

    def test_interview_slot_available_blank_invalid(self):
        self.interview_slot.available = ""
        self._assert_interview_models_are_invalid()

    def test_interview_slot_available_string_invalid(self):
        self.interview_slot.available = "Available"
        self._assert_interview_models_are_invalid()
    
    def test_interview_scheduled_time_null_invalid(self):
        self.interview.scheduled_time = None
        self._assert_interview_models_are_invalid()

    def test_interview_scheduled_time_blank_invalid(self):
        self.interview.scheduled_time = ""
        self._assert_interview_models_are_invalid()

    def test_interview_scheduled_time_string_invalid(self):
        self.interview.scheduled_time = "Date"
        self._assert_interview_models_are_invalid()

    def test_interview_employer_null_invalid(self):
        self.interview.employer = None
        self._assert_interview_models_are_invalid()

    def test_interview_jobseeker_null_invalid(self):
        self.interview.jobseeker = None
        self._assert_interview_models_are_invalid()

    def test_interview_slot_null_invalid(self):
        self.interview.slot = None
        self._assert_interview_models_are_invalid()

    def test_interview_status_null_invalid(self):
        self.interview.status = None
        self._assert_interview_models_are_invalid()

    def test_interview_status_blank_invalid(self):
        self.interview.status = ""
        self._assert_interview_models_are_invalid()

    def _assert_interview_models_are_valid(self):
        try:
            self.interview_slot.full_clean()
            self.interview.full_clean()
        except ValidationError:
            self.fail("Interview models should be valid")

    def _assert_interview_models_are_invalid(self):
        with self.assertRaises(AssertionError):
            self._assert_interview_models_are_valid()