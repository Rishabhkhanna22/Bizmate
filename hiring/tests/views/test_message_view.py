from django.test import TestCase
from django.contrib.auth.models import User
from hiring.models.message import Message, Conversation
from django.urls import reverse
from django.db.utils import IntegrityError

class MessageViewTests(TestCase):
    def setUp(self):
        """Set up test users and login"""
        self.user1 = User.objects.create_user(username="user1", password="password123")
        self.user2 = User.objects.create_user(username="user2", password="password123")
        self.user3 = User.objects.create_user(username="user3", password="password123")
        self.client.login(username="user1", password="password123")

    def test_start_conversation(self):
        self.client.force_login(self.user1)
        
        response = self.client.post(
            reverse("send_message", kwargs={"user_id": self.user2.id}),
            {"content": "Hey, let's chat!"}
        )
        self.assertEqual(response.status_code, 302)  
        response = self.client.get(reverse("message_list"))
        self.assertContains(response, f"Chat with {self.user2.username}")


    def test_post_send_message(self):
        """Test sending a message between users"""
        conversation = Conversation.objects.create()
        conversation.participants.set([self.user1, self.user2])

        response = self.client.post(reverse("send_message", args=[self.user2.id]), {
            "content": "Hello, user2!"
        })

        self.assertEqual(response.status_code, 302)  # Redirect after sending
        self.assertTrue(Message.objects.filter(sender=self.user1, receiver=self.user2, content="Hello, user2!").exists())
    
    def test_get_send_message(self):
        """Test get sending a message between users"""
        conversation = Conversation.objects.create()
        conversation.participants.set([self.user1, self.user2])

        response = self.client.get(reverse("send_message", args=[self.user2.id]))

        self.assertTemplateUsed("send_message.html")
        self.assertIn("conversation", response.context)
        self.assertIn("recipient", response.context)


    def test_conversation_creation_on_message_send(self):
        """Ensure conversation is created if it does not exist"""
        response = self.client.post(reverse("send_message", args=[self.user2.id]), {
            "content": "New conversation!"
        })
        self.assertEqual(response.status_code, 302)
        self.assertTrue(Conversation.objects.filter(participants=self.user1).filter(participants=self.user2).exists())

    def test_cannot_access_others_conversation(self):
        """Ensure a user cannot access a conversation they are not part of"""
        conversation = Conversation.objects.create()
        conversation.participants.set([self.user1, self.user2])

        self.client.login(username="user3", password="password123")
        response = self.client.get(reverse("message_detail", args=[self.user1.id]))
        self.assertEqual(response.status_code, 403)  # Expect forbidden instead of 404

    def test_view_conversation(self):
        """Test viewing a conversation"""
        conversation = Conversation.objects.create()
        conversation.participants.set([self.user1, self.user2])

        Message.objects.create(sender=self.user1, receiver=self.user2, content="Test message", conversation=conversation)
        response = self.client.get(reverse("message_detail", args=[self.user2.id]))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Test message")

    def test_message_creation_without_receiver(self):
        """Ensure messages without a receiver fail"""
        with self.assertRaises(IntegrityError):
            Message.objects.create(sender=self.user1, content="This should fail")

    def test_message_list_view(self):
        """Test if messages appear in the message list"""
        conversation = Conversation.objects.create()
        conversation.participants.set([self.user1, self.user2])

        Message.objects.create(sender=self.user1, 
                               receiver=self.user2, 
                               content="Hello!", 
                               conversation=conversation
                               )
        self.client.force_login(self.user1)
        response = self.client.get(reverse("message_list"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, f"Chat with {self.user2.username}")

    def test_message_list_no_conversations(self):
        """Test message list when no conversations exist"""
        response = self.client.get(reverse("message_list"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "You have no active conversations.")
    
    def test_start_conversation_view_with_query(self):
        """Test start conversation with user with no previous messages shared between them"""
        self.url = f'{reverse('start_conversation')}?query={self.user2.username}'

        response = self.client.get(self.url)

        self.assertTemplateUsed("start_conversation.html")
        self.assertIn('users', response.context)
        self.assertNotContains(response, 'user1')
        self.assertContains(response, 'user2')
    
    def test_start_conversation_view_with_no_query(self):
        """Test start conversation with user with no query"""
        self.url = reverse('start_conversation')

        response = self.client.get(self.url)

        self.assertTemplateUsed("start_conversation.html")
        self.assertIn('users', response.context)
        self.assertNotContains(response, 'user1')
        self.assertContains(response, 'user2')
        self.assertContains(response, 'user3')
    
    def test_unauthenticated_user_cannot_start_conversation(self):
        """Test start conversation with not logged in is invalid"""
        self.client.logout()
        
        self.url = reverse('start_conversation')
        response = self.client.get(self.url)

        expected_redirect_url = f'{reverse('sign_in')}?next={self.url}'
        self.assertRedirects(response, expected_redirect_url, status_code=302, target_status_code=200)


