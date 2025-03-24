from django.contrib.auth.models import User
from django.test import TestCase

from hiring.models import Conversation, Message

class MessageTestCase(TestCase):
    """Tests for Message model."""

    fixtures = [
        'hiring/tests/fixtures/users.json',
        'hiring/tests/fixtures/preferences.json',
    ]

    def setUp(self):
        self.conversation = Conversation.objects.create()
        self.user1 = User.objects.get(id=1)
        self.user2 = User.objects.get(id=2)
        self.conversation.participants.set([self.user1, self.user2])

    def test_Message_participants(self):
        message = Message.objects.create(conversation=self.conversation, sender=self.user1, receiver=self.user2, content="Hello")
        self.assertEqual(str(message), f"Message from {message.sender.username} to {message.receiver.username} at {message.timestamp}")
