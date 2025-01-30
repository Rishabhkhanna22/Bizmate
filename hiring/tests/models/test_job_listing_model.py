from django.core.exceptions import ValidationError
from django.test import TestCase

import datetime

from hiring.models import JobListing, Employer, User, RemoteOptions, DaysOfWeek

class JobListingTestCase(TestCase):
    
    fixtures = [
        'hiring/tests/fixtures/default_employer.json'
    ]

    def setUp(self):
        self.user = User.objects.get(username="@johndoe")
        self.employer = Employer.objects.get(user=self.user)
        self.listing = JobListing.objects.get(employer=self.employer)
        
        """self.listing.remote_options.set(RemoteOptions.objects.get_or_create(choice='R'))
        self.listing.days_of_week.set(DaysOfWeek.objects.get_or_create(day='MO'))"""
    
    def test_valid_listing_is_valid(self):
        self._assert_job_listing_is_valid()
    
    def test_listing_without_employer_is_invalid(self):
        self.listing.employer = None
        self._assert_job_listing_is_invalid()

    def test_delete_employer_deletes_listing(self):
        self.assertEqual(JobListing.objects.count(), 1)
        self.user.delete()
        self.assertEqual(JobListing.objects.count(), 0)
    
    def test_listing_blank_job_title_invalid(self):
        self.listing.job_title = ""
        self._assert_job_listing_is_invalid()
    
    def test_listing_no_job_title_invalid(self):
        self.listing.job_title = None
        self._assert_job_listing_is_invalid()
    
    def test_listing_job_title_lt_4_invalid(self):
        self.listing.job_title = "x" * 3
        self._assert_job_listing_is_invalid()
    
    def test_listing_job_title_equal_4_valid(self):
        self.listing.job_title = "x" * 4
        self._assert_job_listing_is_valid()

    def test_listing_job_title_equal_64_valid(self):
        self.listing.job_title = "x" * 64
        self._assert_job_listing_is_valid()

    def test_listing_job_title_gt_64_invalid(self):
        self.listing.job_title = "x" * 65
        self._assert_job_listing_is_invalid()

    def test_listing_description_null_invalid(self):
        self.listing.description = None
        self._assert_job_listing_is_invalid()

    def test_listing_description_long_valid(self):
        self.listing.description = "x" * 10000000
        self._assert_job_listing_is_valid()

    def test_listing_work_type_null_invalid(self):
        self.listing.work_type = None
        self._assert_job_listing_is_invalid()

    def test_listing_work_type_invalid_choice_invalid(self):
        self.listing.work_type = 'S'
        self._assert_job_listing_is_invalid()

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

    def test_listing_char_date_created_invalid(self):
        self.listing.date_created = "S"
        self._assert_job_listing_is_invalid()

    def test_listing_char_date_last_modified_invalid(self):
        self.listing.date_last_modified= "S"
        self._assert_job_listing_is_invalid()

    def _assert_job_listing_is_valid(self):
        try:
            self.listing.full_clean()
        except ValidationError:
            self.fail("Listing should be valid")
    
    def _assert_job_listing_is_invalid(self):
        with self.assertRaises(AssertionError):
            self._assert_job_listing_is_valid()




