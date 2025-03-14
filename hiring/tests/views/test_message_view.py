'''from django.test import TestCase
from django.contrib.auth.models import User
from hiring.models.message import Message, Conversation
from django.urls import reverse
from django.db.utils import IntegrityError

class MessageViewTests(TestCase):
    def setUp(self):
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


    def test_send_message(self):
        conversation = Conversation.objects.create()
        conversation.participants.set([self.user1, self.user2])

        response = self.client.post(reverse("send_message", args=[self.user2.id]), {
            "content": "Hello, user2!"
        })
        self.assertEqual(response.status_code, 302) 
        self.assertTrue(Message.objects.filter(sender=self.user1, receiver=self.user2, content="Hello, user2!").exists())

    def test_conversation_creation_on_message_send(self):
        response = self.client.post(reverse("send_message", args=[self.user2.id]), {
            "content": "New conversation!"
        })
        self.assertEqual(response.status_code, 302)
        self.assertTrue(Conversation.objects.filter(participants=self.user1).filter(participants=self.user2).exists())

    def test_cannot_access_others_conversation(self):
        conversation = Conversation.objects.create()
        conversation.participants.set([self.user1, self.user2])
        self.client.login(username="user3", password="password123")
        response = self.client.get(reverse("message_detail", args=[self.user1.id]))
        self.assertEqual(response.status_code, 403)  

    def test_view_conversation(self):
        conversation = Conversation.objects.create()
        conversation.participants.set([self.user1, self.user2])
        Message.objects.create(sender=self.user1, receiver=self.user2, content="Test message", conversation=conversation)
        response = self.client.get(reverse("message_detail", args=[self.user2.id]))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Test message")

    def test_message_creation_without_receiver(self):
        with self.assertRaises(IntegrityError):
            Message.objects.create(sender=self.user1, content="This should fail")

    def test_message_list_view(self):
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
        response = self.client.get(reverse("message_list"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "You have no active conversations.")'''


