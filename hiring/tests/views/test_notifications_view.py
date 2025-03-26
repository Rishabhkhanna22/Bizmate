from django.test import TestCase
from django.urls import reverse
from django.contrib.auth.models import User

from hiring.models import Notification


class NotificationsViewTestCase(TestCase):

    fixtures = [
        'hiring/tests/fixtures/users.json',
        'hiring/tests/fixtures/preferences.json',
    ]

    def setUp(self):
        self.user = User.objects.first()
        self.client.login(username="@johndoe", password="Password123")
        self.url = reverse('notifications')

        self.read_notification1 = Notification.objects.create(
            recipient=self.user,
            type="Read Notification 1",
            is_read=True
        )
        self.read_notification2 = Notification.objects.create(
            recipient=self.user,
            type="Read Notification 2",
            is_read=True
        )

        self.unread_notification1 = Notification.objects.create(
            recipient=self.user,
            type="Unread Notification 1",
            is_read=False
        )
        self.unread_notification2 = Notification.objects.create(
            recipient=self.user,
            type="Unread Notification 2",
            is_read=False
        )

    def test_notifications_url(self):
        self.assertEqual(self.url, '/notifications/')

    def test_get_notifications_not_logged_in(self):
        self.client.logout()
        response = self.client.get(self.url, follow=True)
        expected_redirect_url = f'{reverse('sign_in')}?next=/notifications/'
        self.assertRedirects(response, expected_redirect_url, status_code=302, target_status_code=200)

    def test_notifications_view_logged_in(self):
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'hiring/notification_list.html')

        notifications = list(response.context['notification_list'])

        self.assertEqual(len(notifications), 4)
        self.assertIn(self.read_notification1, notifications)
        self.assertIn(self.read_notification2, notifications)
        self.assertIn(self.unread_notification1, notifications)
        self.assertIn(self.unread_notification2, notifications)
