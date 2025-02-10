from django.core.exceptions import ValidationError
from django.test import TestCase
from django.contrib.auth.models import User

import datetime

from hiring.models import JobPosting, RemoteOptions, DaysOfWeek, JobType

class JobPostingTestCase(TestCase):

    fixtures = [
        'hiring/tests/fixtures/users.json',
        'hiring/tests/fixtures/job_postings.json',
    ]

    def setUp(self):
        self.user = User.objects.get(username="@johndoe")
        # self.listing = JobPosting.objects.get(company="Doe Company")
        self.listing = self.user.jobposting_set.first()

    def test_valid_listing_is_valid(self):
        self._assert_job_listing_is_valid()

    # Company field now depends on company_name in Employer model
    # def test_listing_without_company_is_invalid(self):
    #     self.listing.company = None
    #     self._assert_job_listing_is_invalid()

    def test_listing_blank_title_invalid(self):
        self.listing.title = ""
        self._assert_job_listing_is_invalid()
    
    def test_listing_no_title_invalid(self):
        self.listing.title = None
        self._assert_job_listing_is_invalid()
    
    def test_listing_title_lt_4_invalid(self):
        self.listing.title = "x" * 3
        self._assert_job_listing_is_invalid()
    
    def test_listing_title_equal_4_valid(self):
        self.listing.title = "x" * 4
        self._assert_job_listing_is_valid()

    def test_listing_title_equal_50_valid(self):
        self.listing.title = "x" * 50
        self._assert_job_listing_is_valid()

    def test_listing_title_gt_50_invalid(self):
        self.listing.title = "x" * 51
        self._assert_job_listing_is_invalid()

    def test_listing_description_null_invalid(self):
        self.listing.description = None
        self._assert_job_listing_is_invalid()

    def test_listing_description_long_valid(self):
        self.listing.description = "x" * 10000000
        self._assert_job_listing_is_valid()

    def test_listing_with_valid_job_type_valid(self):
        self.listing.job_types.add(JobType.objects.get_or_create(name='FT')[0])
        self._assert_job_listing_is_valid()

    def test_listing_with_invalid_job_type_invalid(self):
        job_type = JobType.objects.create(name='AA')
        with self.assertRaises(ValidationError):
            job_type.full_clean()

    def test_listing_with_many_job_types_valid(self):
        self.listing.job_types.add(JobType.objects.get_or_create(name='FT')[0])
        self.listing.job_types.add(JobType.objects.get_or_create(name='PT')[0])
        self._assert_job_listing_is_valid()
        self.assertEqual(self.listing.job_types.count(), 2)

    def test_listing_sector_null_invalid(self):
        self.listing.sector = None
        self._assert_job_listing_is_invalid()

    def test_listing_sector_equal_64_valid(self):
        self.listing.sector = 'x' * 64
        self._assert_job_listing_is_valid()
    
    def test_listing_sector_gt_64_invalid(self):
        self.listing.sector = 'x' * 65
        self._assert_job_listing_is_invalid()

    def test_listing_with_valid_remote_option_valid(self):
        self.listing.remote_options.add(RemoteOptions.objects.get_or_create(choice='O')[0])
        self._assert_job_listing_is_valid()

    def test_listing_with_invalid_remote_option_invalid(self):
        remoteOption = RemoteOptions.objects.create(choice='S')
        with self.assertRaises(ValidationError):
            remoteOption.full_clean()

    def test_listing_with_many_remote_options_valid(self):
        self.listing.remote_options.add(RemoteOptions.objects.get_or_create(choice='O')[0])
        self.listing.remote_options.add(RemoteOptions.objects.get_or_create(choice='H')[0])
        self._assert_job_listing_is_valid()
        self.assertEqual(self.listing.remote_options.count(), 2)

    def test_listing_blank_location_invalid(self):
        self.listing.location = ""
        self._assert_job_listing_is_invalid()

    def test_listing_null_location_invalid(self):
        self.listing.location = None
        self._assert_job_listing_is_invalid()  

    def test_listing_location_lte_100_valid(self):
        self.listing.location = "x" * 100
        self._assert_job_listing_is_valid()

    def test_listing_location_gt_100_invalid(self):
        self.listing.location = "x" * 101
        self._assert_job_listing_is_invalid()

    def test_listing_postcode_lte_8_valid(self):
        self.listing.postcode = "ABCD EFG"
        self._assert_job_listing_is_valid()
    
    def test_listing_postcode_gt_8_invalid(self):
        self.listing.postcode = "A" * 9
        self._assert_job_listing_is_invalid()

    def test_listing_null_salary_format_invalid(self):
        self.listing.salary_format = None
        self._assert_job_listing_is_invalid()

    def test_listing_invalid_salary_format_invalid(self):
        self.listing.salary_format = 'A'
        self._assert_job_listing_is_invalid()

    def test_listing_null_salary_invalid(self):
        self.listing.salary = None
        self._assert_job_listing_is_invalid()

    def test_listing_char_salary_invalid(self):
        self.listing.salary = 'C'
        self._assert_job_listing_is_invalid()
    
    def test_listing_salary_gte_0_valid(self):
        self.listing.salary = 0
        self._assert_job_listing_is_valid()

    def test_listing_salary_lt_0_invalid(self):
        self.listing.salary = -1
        self._assert_job_listing_is_invalid()

    def test_listing_start_time_blank_valid(self):
        self.listing.start_time = ""
        self._assert_job_listing_is_valid()

    def test_listing_start_time_null_valid(self):
        self.listing.start_time = None
        self._assert_job_listing_is_valid()

    def test_listing_char_start_time_invalid(self):
        self.listing.start_time = 'S'
        self._assert_job_listing_is_invalid()
    
    def test_listing_invalid_start_time_invalid(self):
        self.listing.start_time = '25:00'
        self._assert_job_listing_is_invalid()

    def test_listing_end_time_blank_valid(self):
        self.listing.end_time = ""
        self._assert_job_listing_is_valid()

    def test_listing_end_time_null_valid(self):
        self.listing.end_time = None
        self._assert_job_listing_is_valid()

    def test_listing_char_end_time_invalid(self):
        self.listing.end_time = 'S'
        self._assert_job_listing_is_invalid()
    
    def test_listing_invalid_end_time_invalid(self):
        self.listing.end_time = '25:00'
        self._assert_job_listing_is_invalid()

    def test_listing_valid_day_valid(self):
        self.listing.days_of_week.add(DaysOfWeek.objects.get_or_create(day='MO')[0])
        self._assert_job_listing_is_valid()

    def test_listing_with_invalid_day_invalid(self):
        day = DaysOfWeek.objects.create(day='S')
        with self.assertRaises(ValidationError):
            day.full_clean()

    def test_listing_with_many_days_valid(self):
        self.listing.days_of_week.add(DaysOfWeek.objects.get_or_create(day='MO')[0])
        self.listing.days_of_week.add(DaysOfWeek.objects.get_or_create(day='SU')[0])
        self.listing.days_of_week.add(DaysOfWeek.objects.get_or_create(day='WE')[0])
        self._assert_job_listing_is_valid()
        self.assertEqual(self.listing.days_of_week.count(), 3)

    def test_listing_default_open(self):
        self.assertEqual(self.listing.application_is_open, True)

    def test_listing_application_open_blank_invalid(self):
        self.listing.application_is_open = ""
        self._assert_job_listing_is_invalid()

    def test_listing_application_open_null_invalid(self):
        self.listing.application_is_open = None
        self._assert_job_listing_is_invalid()

    def test_listing_created_by_is_invalid(self):
        self.listing.created_by = None
        self._assert_job_listing_is_invalid()

    def test_delete_created_by_user_deletes_listing(self):
        self.assertEqual(JobPosting.objects.count(), 2)
        self.user.delete()
        self.assertEqual(JobPosting.objects.count(), 1)

    def test_listing_char_created_at_invalid(self):
        self.listing.created_at = "S"
        self._assert_job_listing_is_invalid()

    def test_listing_char_updated_at_invalid(self):
        self.listing.updated_at = "S"
        self._assert_job_listing_is_invalid()

    def _assert_job_listing_is_valid(self):
        try:
            self.listing.full_clean()
        except ValidationError:
            self.fail("Listing should be valid")
    
    def _assert_job_listing_is_invalid(self):
        with self.assertRaises(AssertionError):
            self._assert_job_listing_is_valid()
