from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth.models import User
from hiring.models import Jobseeker
from hiring.views import get_chatbot_response

class ChatbotTests(TestCase):
    def setUp(self):
        # Create a test user (jobseeker)
        self.user = User.objects.create_user(username='testuser', password='testpass123')
        self.jobseeker = Jobseeker.objects.create(user=self.user)

        # Create a test client and log in the user
        self.client = Client()
        self.client.login(username='testuser', password='testpass123')

    def test_chatbot_page_loads(self):
        # Test that the chatbot page loads correctly
        response = self.client.get(reverse('chatbot'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'chatbot.html')
        self.assertContains(response, "FAQ Chatbot")

    def test_chatbot_single_keyword_variation(self):
        # Test that the chatbot responds correctly to a question with a keyword variation
        response = self.client.post(reverse('chatbot'), {'user_input': 'How do I log in?'})
        self.assertEqual(response.status_code, 200)
        string = "To log in, click on 'Sign In' in the top-right corner of the page."
        self._assert_chatbot_reply_contains_text(response, string)

    def test_chatbot_multiple_keyword_variations(self):
        # Test that the chatbot combines responses for multiple keyword variations
        response = self.client.post(reverse('chatbot'), {'user_input': 'How do I log in and edit my profile?'})
        self.assertEqual(response.status_code, 200)
        self._assert_chatbot_reply_contains_text(response, "To log in, click on 'Sign In' in the top-right corner of the page.")
        self._assert_chatbot_reply_contains_text(response, "You can edit your profile by clicking on the arrow in the top right corner, then clicking 'Profile'.")

    def test_chatbot_no_keywords(self):
        # Test that the chatbot provides a fallback response when no keywords are found
        response = self.client.post(reverse('chatbot'), {'user_input': 'What is the meaning of life?'})
        self.assertEqual(response.status_code, 200)
        self._assert_chatbot_reply_contains_text(response, "I'm sorry, I don't understand your question. Please try rephrasing or contact our support team at support@bizmate.com.")

    def test_chatbot_empty_input(self):
        # Test that the chatbot handles empty input
        response = self.client.post(reverse('chatbot'), {'user_input': ''})
        self.assertEqual(response.status_code, 200)
        self._assert_chatbot_reply_contains_text(response, "I'm sorry, I don't understand your question. Please try rephrasing or contact our support team at support@bizmate.com.")

    def test_chatbot_case_insensitivity(self):
        # Test that the chatbot is case-insensitive
        response = self.client.post(reverse('chatbot'), {'user_input': 'HOW DO I LOG IN?'})
        self.assertEqual(response.status_code, 200)
        self._assert_chatbot_reply_contains_text(response, "To log in, click on 'Sign In' in the top-right corner of the page.")

    def test_chatbot_special_characters(self):
        # Test that the chatbot handles special characters in the input
        response = self.client.post(reverse('chatbot'), {'user_input': 'How do I log in?!@#$%^&*()'})
        self.assertEqual(response.status_code, 200)
        self._assert_chatbot_reply_contains_text(response, "To log in, click on 'Sign In' in the top-right corner of the page.")

    def _assert_chatbot_reply_contains_text(self, response, string):
        self.assertIn('chatbot_messages', response.context)
        self.assertIsNotNone(response.context['chatbot_messages'][1])
        chatbot_response = response.context['chatbot_messages'][1]

        self.assertIn('text', chatbot_response)
        self.assertIn(string, chatbot_response['text'])

class GetChatbotResponseTests(TestCase):
    def test_get_chatbot_response_single_keyword(self):
        # Test that get_chatbot_response responds correctly to a question with one keyword
        response = get_chatbot_response('How do I apply for a job?')
        self.assertIn("To apply for a job, go to the job listing, click on the job title, and then click the 'Apply' button.", response)

    def test_get_chatbot_response_multiple_keywords(self):
        # Test that get_chatbot_response combines responses for multiple keywords
        response = get_chatbot_response('How do I apply for a job and edit my profile?')
        self.assertIn("To apply for a job, go to the job listing, click on the job title, and then click the 'Apply' button.", response)
        self.assertIn("You can edit your profile by clicking on the arrow in the top right corner, then clicking 'Profile'.", response)

    def test_get_chatbot_response_no_keywords(self):
        # Test that get_chatbot_response provides a fallback response when no keywords are found
        response = get_chatbot_response('What is the meaning of life?')
        self.assertEqual(response, "I'm sorry, I don't understand your question. Please try rephrasing or contact our support team at support@bizmate.com.")

    def test_get_chatbot_response_empty_input(self):
        # Test that get_chatbot_response handles empty input
        response = get_chatbot_response('')
        self.assertEqual(response, "I'm sorry, I don't understand your question. Please try rephrasing or contact our support team at support@bizmate.com.")

    def test_get_chatbot_response_case_insensitivity(self):
        # Test that get_chatbot_response is case-insensitive
        response = get_chatbot_response('HOW DO I LOG IN?')
        self.assertEqual(response, "To log in, click on 'Sign In' in the top-right corner of the page.")

    def test_get_chatbot_response_special_characters(self):
        # Test that get_chatbot_response handles special characters in the input
        response = get_chatbot_response('How do I log in?!@#$%^&*()')
        self.assertEqual(response, "To log in, click on 'Sign In' in the top-right corner of the page.")