from django.test import TestCase
from django.urls import reverse
from django.contrib.auth.models import User
from hiring.models import Notification

class ChangeNotificationsToReadViewTestCase(TestCase):

    fixtures = [
        'hiring/tests/fixtures/users.json',
        'hiring/tests/fixtures/preferences.json',
    ]

    def setUp(self):
        self.user = User.objects.first()
        self.client.login(username="@johndoe", password="Password123")

        self.notification = Notification.objects.create(
            recipient=self.user,
            type="Test Notification",
            is_read=False
        )

        self.url = reverse('change_notification_to_read', args=[self.notification.id])

    def test_change_notification_to_read_url(self):
        self.assertEqual(self.url, '/notifications/mark_read/1/')

    def test_get_change_notifications_not_logged_in(self):
        self.client.logout()
        response = self.client.get(self.url, follow=True)
        expected_redirect_url = f'{reverse('login')}?next=/notifications/mark_read/1/'
        self.assertRedirects(response, expected_redirect_url, status_code=302, target_status_code=200)

    def test_get_change_notifications_view_logged_in(self):
        response = self.client.get(self.url, follow=True)
        expected_redirect_url = reverse('notifications')
        self.assertRedirects(response, expected_redirect_url, status_code=302, target_status_code=200)

        self.notification.refresh_from_db()
        self.assertFalse(self.notification.is_read)

    def test_post_change_notifications_view_logged_in(self):
        response = self.client.post(self.url, follow=True)
        expected_redirect_url = reverse('notifications')
        self.assertRedirects(response, expected_redirect_url, status_code=302, target_status_code=200)

        self.notification.refresh_from_db()
        self.assertTrue(self.notification.is_read)

    def test_post_invalid_notification_id(self):
        response = self.client.post(reverse('change_notification_to_read', args=[1000]), follow=True)
        self.assertEqual(response.status_code, 404)
