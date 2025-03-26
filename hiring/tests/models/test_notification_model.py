from django.core.exceptions import ValidationError
from django.test import TestCase
from django.contrib.auth.models import User
from datetime import datetime

from hiring.models import Notification, JobPosting, Application, Message, Conversation


class NotificationTestCase(TestCase):
    """Tests for Notification model."""

    fixtures = [
        'hiring/tests/fixtures/users.json',
        'hiring/tests/fixtures/preferences.json',
        'hiring/tests/fixtures/job_postings.json',
        'hiring/tests/fixtures/applications.json',
        'hiring/tests/fixtures/conversation.json',
    ]

    def setUp(self):
        self.user = User.objects.get(username="@johndoe")
        self.other_user = User.objects.get(username="@bobsmith")
        self.job_posting = JobPosting.objects.first()
        self.application = Application.objects.first()
        self.message = Message.objects.first()

        self.invite_notification = Notification.objects.create(
            recipient=self.user,
            type=Notification.INVITE,
            job_posting=self.job_posting
        )

    def test_notification_is_valid(self):
        self._assert_notification_is_valid(self.invite_notification)

    def test_notification_creation(self):
        self.assertEqual(self.invite_notification.recipient, self.user)
        self.assertEqual(self.invite_notification.type, Notification.INVITE)
        self.assertTrue(self.invite_notification.created_at)
        self.assertFalse(self.invite_notification.is_read)

    """Recipient field"""

    def test_notification_recipient_is_user(self):
        self.assertIsInstance(self.invite_notification.recipient, User)

    def test_notification_null_recipient_invalid(self):
        self.invite_notification.recipient = None
        self._assert_notification_is_invalid(self.invite_notification)

    def test_notification_other_recipient_valid(self):
        self.invite_notification.recipient = self.other_user
        self._assert_notification_is_valid(self.invite_notification)

    def test_notification_delete_recipient_user_deletes_notification(self):
        count_before = Notification.objects.count()
        self.user.delete()
        count_after = Notification.objects.count()
        self.assertEqual(count_before - 1, count_after)

    """Type field"""

    def test_notification_type_is_string(self):
        self.assertIsInstance(self.invite_notification.type, str)

    def test_notification_blank_type_invalid(self):
        self.invite_notification.type = ""
        self._assert_notification_is_invalid(self.invite_notification)

    def test_notification_null_type_invalid(self):
        self.invite_notification.type = None
        self._assert_notification_is_invalid(self.invite_notification)

    def test_invalid_type_choice_is_invalid(self):
        self.invite_notification.type = "invalid_type"
        self._assert_notification_is_invalid(self.invite_notification)

    """Created at field"""

    def test_notification_created_at_is_datetime(self):
        self.assertIsInstance(self.invite_notification.created_at, datetime)

    """Is read field"""

    def test_notification_is_read_is_boolean(self):
        self.assertIsInstance(self.invite_notification.is_read, bool)

    def test_notification_null_is_read_invalid(self):
        self.invite_notification.is_read = None
        self._assert_notification_is_invalid(self.invite_notification)

    def test_notification_other_is_read_valid(self):
        self.invite_notification.is_read = not self.invite_notification.is_read
        self._assert_notification_is_valid(self.invite_notification)

    """__str__ method"""

    def test_str_method_for_invite(self):
        expected = f"You have received an invite from {self.job_posting.company} to apply for {self.job_posting.title}"
        self.assertEqual(str(self.invite_notification), expected)

    def test_str_method_for_message(self):
        message_notification = Notification.objects.create(
            recipient=self.user,
            type=Notification.MESSAGE,
            message=self.message
        )
        expected = f"You have received a message from {self.message.sender.username}"
        self.assertEqual(str(message_notification), expected)

    def test_str_method_for_status_update(self):
        status_notification = Notification.objects.create(
            recipient=self.user,
            type=Notification.STATUS_UPDATE,
            application=self.application
        )
        expected = (
            f"There is a status update on your application for "
            f"{self.application.job_posting.title} at {self.application.job_posting.company}"
        )
        self.assertEqual(str(status_notification), expected)

    """Helpers"""

    def _assert_notification_is_valid(self, notification):
        try:
            notification.full_clean()
        except ValidationError:
            self.fail("Notification should be valid")

    def _assert_notification_is_invalid(self, notification):
        with self.assertRaises(ValidationError):
            notification.full_clean()
