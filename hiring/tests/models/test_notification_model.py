from django.core.exceptions import ValidationError
from django.test import TestCase
from django.contrib.auth.models import User

from datetime import datetime

from hiring.models import Notification

class NotificationTestCase(TestCase):
    """Tests for Notification model."""

    fixtures = [
        'hiring/tests/fixtures/users.json',
        'hiring/tests/fixtures/preferences.json',
    ]

    def setUp(self):
        self.user = User.objects.get(username="@johndoe")
        self.notification = Notification.objects.create(recipient=self.user, type="test")

    def test_notification_is_valid(self):
        self._assert_notification_is_valid()

    def test_notification_creation(self):
        self.assertEqual(self.notification.recipient, self.user)
        self.assertEqual(self.notification.type, "test")
        self.assertTrue(self.notification.created_at)
        self.assertFalse(self.notification.is_read)

    """Recipient field"""

    def test_notification_recipient_is_user(self):
        self.assertIsInstance(self.notification.recipient, User)

    def test_notification_null_recipient_invalid(self):
        self.notification.recipient = None
        self._assert_notification_is_invalid()

    def test_notification_bool_recipient_invalid(self):
        with self.assertRaises(ValueError):
            self.notification.recipient = True

    def test_notification_other_recipient_valid(self):
        self.notification.recipient = User.objects.get(username="@zuck") if self.notification.recipient.username != "@zuck" else User.objects.get(username="@johndoe")
        self._assert_notification_is_valid()

    def test_notification_delete_recipient_user_deletes_notification(self):
        old_count = Notification.objects.count()
        self.user.delete()
        self.assertEqual(old_count - Notification.objects.count(), 1)

    """Type field"""

    def test_notification_type_is_string(self):
        self.assertIsInstance(self.notification.type, str)

    def test_notification_blank_type_invalid(self):
        self.notification.type = ""
        self._assert_notification_is_invalid()

    def test_notification_null_type_invalid(self):
        self.notification.type = None
        self._assert_notification_is_invalid()

    """Created at field"""

    def test_notification_created_at_is_datetime(self):
        self.assertIsInstance(self.notification.created_at, datetime)

    def test_notification_bool_created_at_invalid(self):
        with self.assertRaises(TypeError):
            self.notification.created_at = True
            self.notification.full_clean()

    # Will only work after setting created_at field to noneditable
    '''
    def test_notification_created_at_auto_now_add(self):
        notification = notification.objects.create(recipient=self.user, type="test2")
        self.assertIsNotNone(notification.created_at)
        original_created_at = notification.created_at
        new_datetime = datetime.now()
        notification.created_at = new_datetime
        notification.save()
        notification.refresh_from_db()
        self.assertEqual(notification.created_at, original_created_at)
    '''

    """Is read field"""

    def test_notification_is_read_is_boolean(self):
        self.assertIsInstance(self.notification.is_read, bool)

    def test_notification_null_is_read_invalid(self):
        self.notification.is_read = None
        self._assert_notification_is_invalid()

    def test_notification_char_is_read_invalid(self):
        self.notification.is_read = 'C'
        self._assert_notification_is_invalid()

    def test_notification_other_is_read_valid(self):
        self.notification.is_read = not self.notification.is_read
        self._assert_notification_is_valid()

    def test_notification__str__method(self):
        expected_string = f"{self.user.username} - test"
        self.assertEqual(self.notification.__str__(), expected_string)
        
    """Helpers"""

    def _assert_notification_is_valid(self):
        try:
            self.notification.full_clean()
        except ValidationError:
            self.fail("Notification should be valid")

    def _assert_notification_is_invalid(self):
        with self.assertRaises(AssertionError):
            self._assert_notification_is_valid()