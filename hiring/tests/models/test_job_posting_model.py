from django.core.exceptions import ValidationError
from django.test import TestCase
from django.contrib.auth.models import User

import datetime

from hiring.models import JobPosting, RemoteOptions, DaysOfWeek, JobType

class JobPostingTestCase(TestCase):

    fixtures = [
        'hiring/tests/fixtures/users.json',
        'hiring/tests/fixtures/job_postings.json',
        'hiring/tests/fixtures/preferences.json',
    ]

    def setUp(self):
        self.user = User.objects.get(username="@johndoe")
        self.posting = JobPosting.objects.get(created_by__employer__company_name="Doe Company")

    def test_valid_posting_is_valid(self):
        self._assert_job_posting_is_valid()

    # Company field now depends on company_name in Employer model
    def test_posting_without_company_is_invalid(self):
        self.posting.company = None
        self._assert_job_posting_is_invalid()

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

    def test_posting_description_null_invalid(self):
        self.posting.description = None
        self._assert_job_posting_is_invalid()

    def test_posting_description_long_valid(self):
        self.posting.description = "x" * 10000000
        self._assert_job_posting_is_valid()

    def test_posting_with_valid_job_type_valid(self):
        self.posting.job_types.add(JobType.objects.get_or_create(name='FT')[0])
        self._assert_job_posting_is_valid()

    def test_posting_with_invalid_job_type_invalid(self):
        job_type = JobType.objects.create(name='AA')
        with self.assertRaises(ValidationError):
            job_type.full_clean()

    def test_posting_with_many_job_types_valid(self):
        self.posting.job_types.add(JobType.objects.get_or_create(name='FT')[0])
        self.posting.job_types.add(JobType.objects.get_or_create(name='PT')[0])
        self._assert_job_posting_is_valid()
        self.assertEqual(self.posting.job_types.count(), 2)

    def test_posting_sector_null_invalid(self):
        self.posting.sector = None
        self._assert_job_posting_is_invalid()

    def test_posting_sector_equal_64_valid(self):
        self.posting.sector = 'x' * 64
        self._assert_job_posting_is_valid()
    
    def test_posting_sector_gt_64_invalid(self):
        self.posting.sector = 'x' * 65
        self._assert_job_posting_is_invalid()

    def test_posting_with_valid_remote_option_valid(self):
        self.posting.remote_options.add(RemoteOptions.objects.get_or_create(choice='O')[0])
        self._assert_job_posting_is_valid()

    def test_posting_with_invalid_remote_option_invalid(self):
        remoteOption = RemoteOptions.objects.create(choice='S')
        with self.assertRaises(ValidationError):
            remoteOption.full_clean()

    def test_posting_with_many_remote_options_valid(self):
        self.posting.remote_options.add(RemoteOptions.objects.get_or_create(choice='O')[0])
        self.posting.remote_options.add(RemoteOptions.objects.get_or_create(choice='H')[0])
        self._assert_job_posting_is_valid()
        self.assertEqual(self.posting.remote_options.count(), 2)

    def test_posting_blank_location_invalid(self):
        self.posting.location = ""
        self._assert_job_posting_is_invalid()

    def test_posting_null_location_invalid(self):
        self.posting.location = None
        self._assert_job_posting_is_invalid()  

    def test_posting_location_lte_100_valid(self):
        self.posting.location = "x" * 100
        self._assert_job_posting_is_valid()

    def test_posting_location_gt_100_invalid(self):
        self.posting.location = "x" * 101
        self._assert_job_posting_is_invalid()

    def test_posting_postcode_lte_8_valid(self):
        self.posting.postcode = "ABCD EFG"
        self._assert_job_posting_is_valid()
    
    def test_posting_postcode_gt_8_invalid(self):
        self.posting.postcode = "A" * 9
        self._assert_job_posting_is_invalid()

    def test_posting_null_salary_format_invalid(self):
        self.posting.salary_format = None
        self._assert_job_posting_is_invalid()

    def test_posting_invalid_salary_format_invalid(self):
        self.posting.salary_format = 'A'
        self._assert_job_posting_is_invalid()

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

    def test_posting_start_time_blank_valid(self):
        self.posting.start_time = ""
        self._assert_job_posting_is_valid()

    def test_posting_start_time_null_valid(self):
        self.posting.start_time = None
        self._assert_job_posting_is_valid()

    def test_posting_char_start_time_invalid(self):
        self.posting.start_time = 'S'
        self._assert_job_posting_is_invalid()
    
    def test_posting_invalid_start_time_invalid(self):
        self.posting.start_time = '25:00'
        self._assert_job_posting_is_invalid()

    def test_posting_end_time_blank_valid(self):
        self.posting.end_time = ""
        self._assert_job_posting_is_valid()

    def test_posting_end_time_null_valid(self):
        self.posting.end_time = None
        self._assert_job_posting_is_valid()

    def test_posting_char_end_time_invalid(self):
        self.posting.end_time = 'S'
        self._assert_job_posting_is_invalid()
    
    def test_posting_invalid_end_time_invalid(self):
        self.posting.end_time = '25:00'
        self._assert_job_posting_is_invalid()

    def test_posting_valid_day_valid(self):
        self.posting.days_of_week.add(DaysOfWeek.objects.get_or_create(day='MO')[0])
        self._assert_job_posting_is_valid()

    def test_posting_with_invalid_day_invalid(self):
        day = DaysOfWeek.objects.create(day='S')
        with self.assertRaises(ValidationError):
            day.full_clean()

    def test_posting_with_many_days_valid(self):
        self.posting.days_of_week.add(DaysOfWeek.objects.get_or_create(day='MO')[0])
        self.posting.days_of_week.add(DaysOfWeek.objects.get_or_create(day='SU')[0])
        self.posting.days_of_week.add(DaysOfWeek.objects.get_or_create(day='WE')[0])
        self._assert_job_posting_is_valid()
        self.assertEqual(self.posting.days_of_week.count(), 3)

    def test_posting_default_open(self):
        self.assertEqual(self.posting.application_is_open, True)

    def test_posting_application_open_blank_invalid(self):
        self.posting.application_is_open = ""
        self._assert_job_posting_is_invalid()

    def test_posting_application_open_null_invalid(self):
        self.posting.application_is_open = None
        self._assert_job_posting_is_invalid()

    def test_posting_created_by_is_invalid(self):
        self.posting.created_by = None
        self._assert_job_posting_is_invalid()

    def test_delete_created_by_user_deletes_job_posting(self):
        self.assertEqual(JobPosting.objects.count(), 2)
        self.user.delete()
        self.assertEqual(JobPosting.objects.count(), 1)

    def test_posting_char_created_at_invalid(self):
        self.posting.created_at = "S"
        self._assert_job_posting_is_invalid()

    def test_posting_char_updated_at_invalid(self):
        self.posting.updated_at = "S"
        self._assert_job_posting_is_invalid()

    def test_job_creation(self):
        user = User.objects.create_user(username="employer", password="password123")
        job = JobPosting.objects.create(
            title="Software Engineer",
            description="Develop software applications.",
            sector="IT",
            location="New York",
            postcode="10001",
            salary_format="Y",
            salary=120000,
            created_by=user,
        )
        self.assertEqual(job.title, "Software Engineer")
        self.assertEqual(job.salary, 120000)
        self.assertTrue(job.application_is_open)

    def test_job_types_relation(self):
        full_time = JobType.objects.get(name="FT")
        self.posting.job_types.add(full_time)
        self.assertIn(full_time, self.posting.job_types.all())

    def test_remote_options_relation(self):
        remote = RemoteOptions.objects.get(choice="R")
        self.posting.remote_options.add(remote)
        self.assertIn(remote, self.posting.remote_options.all())

    def test_days_of_week_relation(self):
        monday = DaysOfWeek.objects.get(day="MO")
        self.posting.days_of_week.add(monday)
        self.assertIn(monday, self.posting.days_of_week.all())

    def _assert_job_posting_is_valid(self):
        try:
            self.posting.full_clean()
        except ValidationError:
            self.fail("Job posting should be valid")
    
    def _assert_job_posting_is_invalid(self):
        with self.assertRaises(AssertionError):
            self._assert_job_posting_is_valid()
