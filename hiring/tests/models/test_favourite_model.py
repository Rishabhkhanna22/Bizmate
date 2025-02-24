from django.core.exceptions import ValidationError
from django.test import TestCase
from django.contrib.auth.models import User
from django.db.utils import IntegrityError

from datetime import datetime

from hiring.models import Favourite, Jobseeker, JobPosting

class FavouriteTestCase(TestCase):
    """Tests for Favourite model."""

    fixtures = [
        'hiring/tests/fixtures/users.json',
        'hiring/tests/fixtures/job_postings.json',
        'hiring/tests/fixtures/preferences.json',
    ]

    def setUp(self):
        self.user = User.objects.get(username="@johndoe")
        self.jobseeker = Jobseeker.objects.get(user=self.user)
        self.posting = JobPosting.objects.get(company="Doe Company")
        self.favourite = Favourite.objects.create(job_seeker=self.jobseeker, job_posting=self.posting)

    def test_favourite_is_valid(self):
        self._assert_favourite_is_valid()

    def test_favourite_creation(self):
        self.assertEqual(self.favourite.job_seeker, self.jobseeker)
        self.assertEqual(self.favourite.job_posting, self.posting)
        self.assertTrue(self.favourite.saved_on)

    def test_favourite_to_str(self):
        self.assertEqual(str(self.favourite), f"{self.favourite.job_seeker.user.username} - {self.favourite.job_posting.title}")
        self.favourite.job_posting.title = "abcde"
        self.assertEqual(str(self.favourite), f"{self.favourite.job_seeker.user.username} - abcde")

    def test_favourite_unique_together(self):
        with self.assertRaises(IntegrityError):
            Favourite.objects.create(job_seeker=self.jobseeker, job_posting=self.posting)

    """Job seeker field"""

    def test_favourite_job_seeker_is_jobseeker(self):
        self.assertIsInstance(self.favourite.job_seeker, Jobseeker)

    def test_favourite_null_job_seeker_invalid(self):
        self.favourite.job_seeker = None
        self._assert_favourite_is_invalid()

    def test_favourite_bool_job_seeker_invalid(self):
        with self.assertRaises(ValueError):
            self.favourite.job_seeker = True

    def test_favourite_other_job_seeker_valid(self):
        user = User.objects.get(username="@zuck") if self.user.username != "@zuck" else User.objects.get(username="@johndoe")
        self.favourite.job_seeker = Jobseeker.objects.get(user=user)
        self._assert_favourite_is_valid()

    def test_favourite_delete_job_seeker_jobseeker_deletes_favourite(self):
        old_count = Favourite.objects.count()
        self.user.delete()
        self.assertEqual(old_count - Favourite.objects.count(), 1)

    """Job posting field"""
    def test_favourite_job_posting_is_jobposting(self):
        self.assertIsInstance(self.favourite.job_posting, JobPosting)

    def test_favourite_null_job_posting_invalid(self):
        self.favourite.job_posting = None
        self._assert_favourite_is_invalid()

    def test_favourite_bool_job_posting_invalid(self):
        with self.assertRaises(ValueError):
            self.favourite.job_posting = True

    def test_favourite_other_job_posting_valid(self):
        self.favourite.job_posting = JobPosting.objects.get(company="Facebook") if self.favourite.job_posting.company != "Facebook" else JobPosting.objects.get(company="Doe Company")
        self._assert_favourite_is_valid()

    def test_favourite_delete_job_posting_jobposting_deletes_favourite(self):
        old_count = Favourite.objects.count()
        self.posting.delete()
        self.assertEqual(old_count - Favourite.objects.count(), 1)

    """Saved on field"""

    def test_favourite_saved_on_is_datetime(self):
        self.assertIsInstance(self.favourite.saved_on, datetime)

    def test_favourite_bool_saved_on_invalid(self):
        with self.assertRaises(TypeError):
            self.favourite.saved_on = True
            self.favourite.full_clean()

    # Will only work after setting saved_on field to noneditable
    '''
    def test_favourite_saved_on_auto_now_add(self):
        user = User.objects.get(username="@zuck")
        favourite = Favourite.objects.create(job_seeker=Jobseeker.objects.create(user=user), job_posting=JobPosting.objects.get(company="Facebook"))
        self.assertIsNotNone(favourite.saved_on)
        original_saved_on = favourite.saved_on
        new_datetime = datetime.now()
        favourite.saved_on = new_datetime
        favourite.save()
        favourite.refresh_from_db()
        self.assertEqual(favourite.saved_on, original_saved_on)
    '''

    """Helpers"""

    def _assert_favourite_is_valid(self):
        try:
            self.favourite.full_clean()
        except ValidationError:
            self.fail("Favourite should be valid")

    def _assert_favourite_is_invalid(self):
        with self.assertRaises(AssertionError):
            self._assert_favourite_is_valid()