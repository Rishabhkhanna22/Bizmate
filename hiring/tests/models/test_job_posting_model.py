from django.core.exceptions import ValidationError
from django.test import TestCase
from django.contrib.auth.models import User

import datetime

from hiring.models import JobPosting, Sector, Availability, Location, Education

class JobPostingTestCase(TestCase):
    """Tests for JobPosting model."""

    fixtures = [
        'hiring/tests/fixtures/users.json',
        'hiring/tests/fixtures/job_postings.json',
        'hiring/tests/fixtures/preferences.json',
    ]

    def setUp(self):
        self.user = User.objects.get(username="@johndoe")
        self.posting = JobPosting.objects.get(company="Doe Company")

    def test_valid_posting_is_valid(self):
        self._assert_job_posting_is_valid()

    def test_posting_to_string(self):
        self.assertEqual(str(self.posting), self.posting.title)
        self.assertEqual(str(self.posting), "Worker")
        self.posting.title = "abc"
        self.assertEqual(str(self.posting), "abc")

    """Title field"""

    def test_posting_blank_title_invalid(self):
        self.posting.title = ""
        self._assert_job_posting_is_invalid()

    def test_posting_no_title_invalid(self):
        self.posting.title = None
        self._assert_job_posting_is_invalid()

    def test_posting_title_lt_4_invalid(self):
        self.posting.title = "x" * 3
        self._assert_job_posting_is_invalid()

    def test_posting_title_equal_4_valid(self):
        self.posting.title = "x" * 4
        self._assert_job_posting_is_valid()

    def test_posting_title_equal_50_valid(self):
        self.posting.title = "x" * 50
        self._assert_job_posting_is_valid()

    def test_posting_title_gt_50_invalid(self):
        self.posting.title = "x" * 51
        self._assert_job_posting_is_invalid()

    """Company field"""

    def test_posting_without_company_is_invalid(self):
        self.posting.company = None
        self._assert_job_posting_is_invalid()

    """Description field"""

    def test_posting_description_null_invalid(self):
        self.posting.description = None
        self._assert_job_posting_is_invalid()

    def test_posting_description_long_valid(self):
        self.posting.description = "x" * 100000
        self._assert_job_posting_is_valid()

    """Sector field"""

    def test_posting_with_valid_sector_valid(self):
        self.posting.sector = Sector.objects.get_or_create(name="GO")[0]
        self._assert_job_posting_is_valid()

    def test_posting_with_invalid_sector_invalid(self):
        sector = Sector.objects.create(name="AB")
        with self.assertRaises(ValidationError):
            sector.full_clean()

    """Availabilities field"""

    def test_posting_with_valid_availability_valid(self):
        self.posting.availabilities.add(Availability.objects.get_or_create(name='FT')[0])
        self._assert_job_posting_is_valid()

    def test_posting_with_invalid_availability_invalid(self):
        availability = Availability.objects.create(name='AA')
        with self.assertRaises(ValidationError):
            availability.full_clean()

    def test_posting_with_many_availabilities_valid(self):
        self.posting.availabilities.add(Availability.objects.get_or_create(name='FT')[0])
        self.posting.availabilities.add(Availability.objects.get_or_create(name='PT')[0])
        self._assert_job_posting_is_valid()
        self.assertEqual(self.posting.availabilities.count(), 5)

    """Location field"""

    def test_posting_with_valid_location_valid(self):
        self.posting.location = Location.objects.get_or_create(code=1)[0]
        self._assert_job_posting_is_valid()

    def test_posting_with_invalid_location_invalid(self):
        location = Location.objects.create(code=100)
        with self.assertRaises(ValidationError):
            location.full_clean()

    """Minimum criteria field"""

    def test_posting_with_valid_minimum_criteria_valid(self):
        self.posting.minimum_criteria = Education.objects.get_or_create(level=1)[0]
        self._assert_job_posting_is_valid()

    def test_posting_with_invalid_minimum_criteria_invalid(self):
        minimum_criteria = Education.objects.create(level=100)
        with self.assertRaises(ValidationError):
            minimum_criteria.full_clean()

    """Desired criteria field"""

    def test_posting_with_valid_desired_criteria_valid(self):
        self.posting.desired_criteria = Education.objects.get_or_create(level=1)[0]
        self._assert_job_posting_is_valid()

    def test_posting_with_invalid_desired_criteria_invalid(self):
        desired_criteria = Education.objects.create(level=100)
        with self.assertRaises(ValidationError):
            desired_criteria.full_clean()

    """Salary field"""

    def test_posting_null_salary_invalid(self):
        self.posting.salary = None
        self._assert_job_posting_is_invalid()

    def test_posting_char_salary_invalid(self):
        self.posting.salary = 'C'
        self._assert_job_posting_is_invalid()

    def test_posting_salary_gte_0_valid(self):
        self.posting.salary = 0
        self._assert_job_posting_is_valid()

    def test_posting_salary_lt_0_invalid(self):
        self.posting.salary = -1
        self._assert_job_posting_is_invalid()

    """Application is open field"""

    def test_posting_default_open(self):
        self.assertEqual(self.posting.application_is_open, True)

    def test_posting_application_open_blank_invalid(self):
        self.posting.application_is_open = ""
        self._assert_job_posting_is_invalid()

    def test_posting_application_open_null_invalid(self):
        self.posting.application_is_open = None
        self._assert_job_posting_is_invalid()

    """Created by field"""

    def test_posting_created_by_is_invalid(self):
        self.posting.created_by = None
        self._assert_job_posting_is_invalid()

    def test_delete_created_by_user_deletes_job_posting(self):
        self.assertEqual(JobPosting.objects.count(), 2)
        self.user.delete()
        self.assertEqual(JobPosting.objects.count(), 1)

    """Created at field"""

    def test_posting_char_created_at_invalid(self):
        self.posting.created_at = "S"
        self._assert_job_posting_is_invalid()

    """Updated at field"""

    def test_posting_char_updated_at_invalid(self):
        self.posting.updated_at = "S"
        self._assert_job_posting_is_invalid()

    """Helpers"""

    def _assert_job_posting_is_valid(self):
        try:
            self.posting.full_clean()
        except ValidationError:
            self.fail("Job posting should be valid")

    def _assert_job_posting_is_invalid(self):
        with self.assertRaises(AssertionError):
            self._assert_job_posting_is_valid()
