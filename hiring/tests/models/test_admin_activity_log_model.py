from django.core.exceptions import ValidationError
from django.test import TestCase
from django.contrib.auth.models import User
from django.utils.timezone import now
from datetime import timedelta

from hiring.models import AdminActivityLog, Jobseeker


class AdminActivityLogTestCase(TestCase):
    """Tests for AdminActivityLog model."""

    fixtures = [
        'hiring/tests/fixtures/users.json',
        'hiring/tests/fixtures/job_postings.json',
        'hiring/tests/fixtures/preferences.json',
    ]

    def setUp(self):
        self.admin_user = User.objects.get(username="@admin")
        self.log_entry = AdminActivityLog.objects.create(
            admin_user=self.admin_user,
            action_type="DELETE",
            object_repr=str(Jobseeker.objects.get(pk=1)),
            timestamp=now(),
        )

    def test_valid_admin_activity_log_is_valid(self):
        """Test if a valid AdminActivityLog instance is valid."""
        self._assert_admin_activity_log_is_valid()

    def test_admin_activity_log_to_str(self):
        """Test string representation of AdminActivityLog."""
        expected_str = f"{self.admin_user.username} {self.log_entry.action_type} {self.log_entry.object_repr} at {self.log_entry.timestamp}"
        self.assertEqual(str(self.log_entry), expected_str)

    def test_admin_is_user(self):
        self.assertIsInstance(self.log_entry.admin_user, User)

    def test_admin_activity_log_with_null_admin_is_invalid(self):
        self.log_entry.admin_user = None
        self._assert_admin_activity_log_is_invalid()

    def test_admin_activity_log_with_blank_admin_is_invalid(self):
        with self.assertRaises(ValueError):
            self.log_entry.admin_user = ""

    def test_object_repr_is_str(self):
        self.assertIsInstance(self.log_entry.object_repr, str)

    def test_admin_activity_log_with_object_repr_blank_invalid(self):
        self.log_entry.object_repr = ""
        self._assert_admin_activity_log_is_invalid()

    def test_admin_activity_log_timestamp_auto_now(self):
        self.assertAlmostEqual(self.log_entry.timestamp, now(), delta=timedelta(seconds=1))

    """Helpers"""

    def _assert_admin_activity_log_is_valid(self):
        """Helper to check if the model instance is valid."""
        try:
            self.log_entry.full_clean()
        except ValidationError:
            self.fail("AdminActivityLog should be valid")

    def _assert_admin_activity_log_is_invalid(self):
        """Helper to check if the model instance is invalid."""
        with self.assertRaises(ValidationError):
            self.log_entry.full_clean()
