from django.test import TestCase

from hiring.models import Conversation

class ConversationTestCase(TestCase):
    """Tests for Conversation model."""

    fixtures = [
        'hiring/tests/fixtures/users.json',
        'hiring/tests/fixtures/preferences.json',
    ]

    def setUp(self):
        self.conversation = Conversation.objects.create()

    def test_conversation_participants(self):
        self.conversation.participants.set([1, 2])
        self.assertEqual(str(self.conversation), "Conversation between @johndoe, @zuck")
