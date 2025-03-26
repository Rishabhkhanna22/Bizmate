from django.test import TestCase
from django.core import mail
from django.contrib.auth.models import User
from hiring.helpers.admin import send_admin_email

class SendAdminEmailTestCase(TestCase):

    fixtures = [
        'hiring/tests/fixtures/users.json',
        'hiring/tests/fixtures/preferences.json',
    ]

    def setUp(self):
        self.user = User.objects.first()

    def test_email_sent_on_admin_action(self):
        send_admin_email(self.user, 'activate')
        self.assertEqual(len(mail.outbox), 1)
        self.assertEqual(mail.outbox[0].subject, "Activated Account")
        self.assertIn(self.user.email, mail.outbox[0].to)

    def test_email_content_on_admin_action(self):
        send_admin_email(self.user, 'activate')
        email_body = mail.outbox[0].body
        self.assertIn('Hello John Doe', email_body)
        self.assertIn('Admin has reviewed your account and has decided to activate it.', email_body)