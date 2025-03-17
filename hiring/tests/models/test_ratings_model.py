from django.core.exceptions import ValidationError
from django.test import TestCase
from django.contrib.auth.models import User
from django.db.utils import IntegrityError
from django.urls import reverse

from datetime import datetime

from hiring.models import Jobseeker, Employer, Company, Rating

class RatingTestCase(TestCase):

    fixtures = [
        'hiring/tests/fixtures/users.json',
        'hiring/tests/fixtures/job_postings.json',
        'hiring/tests/fixtures/preferences.json',
    ]

    def setUp(self):
        self.jobseeker = Jobseeker.objects.first()
        self.company = Company.objects.first()
        Rating.objects.create(
            jobseeker=self.jobseeker,
            company=self.company,
            value=1
        )
        self.rating = Rating.objects.first()

    def test_valid_rating_is_valid(self):
        self._assert_rating_is_valid()

    def test_null_jobseeker_is_invalid(self):
        self.rating.jobseeker = None
        with self.assertRaises(ValueError):
            self.rating.save()
        

    def test_updating_jobseeker_is_invalid(self):
        self.rating.jobseeker = Jobseeker.objects.all()[1]
        with self.assertRaises(ValueError):
            self.rating.save()

    def test_delete_jobseeker_deletes_rating(self):
        beforeCount = Rating.objects.count()
        self.jobseeker.delete()
        afterCount = Rating.objects.count()
        self.assertEqual(beforeCount, afterCount + 1)

    def test_null_company_is_invalid(self):
        self.rating.company = None
        with self.assertRaises(ValueError):
            self.rating.save()

    def test_updating_company_is_invalid(self):
        self.rating.company = Company.objects.all()[1]
        with self.assertRaises(ValueError):
            self.rating.save()

    def test_delete_company_deletes_rating(self):
        beforeCount = Rating.objects.count()
        self.company.delete()
        afterCount = Rating.objects.count()
        self.assertEqual(beforeCount, afterCount + 1)

    def test_null_value_is_invalid(self):
        self.rating.value = None
        self._assert_rating_is_invalid()

    def test_value_lt_0_invalid(self):
        self.rating.value = -1
        self._assert_rating_is_invalid()

    def test_value_gte_0_is_valid(self):
        self.rating.value = 0
        self._assert_rating_is_valid()

    def test_value_lt_5_is_valid(self):
        self.rating.value = 5
        self._assert_rating_is_valid()

    def test_value_gt_5_is_invalid(self):
        self.rating.value = 6
        self._assert_rating_is_invalid()

    def test_rating_created_at_is_datetime(self):
        self.assertIsInstance(self.rating.created_at, datetime)

    def test_update_rating_does_not_change_created_at(self):
        initial_time = self.rating.created_at
        self.rating.value = 3
        self.rating.save()
        self.rating.refresh_from_db()
        new_time = self.rating.created_at
        self.assertEqual(initial_time, new_time)

    def test_updating_created_at_is_invalid(self):
        self.rating.created_at = datetime.now()
        with self.assertRaises(ValueError):
            self.rating.save()

    def test_rating_updated_at_is_datetime(self):
        self.assertIsInstance(self.rating.updated_at, datetime)

    def test_update_rating_changes_updated_at(self):
        initial_time = self.rating.updated_at
        self.rating.value = 3
        self.rating.save()
        self.rating.refresh_from_db()
        new_time = self.rating.updated_at
        self.assertNotEqual(initial_time, new_time)

    def test_get_absolute_url(self):
        url = self.rating.get_absolute_url()
        expected_url = reverse('rating_view', args=[self.rating.pk])
        self.assertEqual(url, expected_url)

    def test_duplicate_rating_invalid(self):
        other_rating = Rating(jobseeker=self.jobseeker, company=self.company, value=1)
        with self.assertRaises(ValidationError):
            other_rating.full_clean()

    def _assert_rating_is_valid(self):
        try:
            self.rating.full_clean()
        except ValidationError:
            self.fail("Rating should be valid")

    def _assert_rating_is_invalid(self):
        with self.assertRaises(AssertionError):
            self._assert_rating_is_valid()