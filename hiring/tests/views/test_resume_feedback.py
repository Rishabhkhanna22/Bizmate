from django.test import TestCase
from django.urls import reverse
from django.contrib.auth.models import User
from unittest.mock import patch

from hiring.models import Jobseeker


class ResumeFeedbackTest(TestCase):

    def setUp(self):
        self.jobseeker = self.create_jobseeker('testuser')

    def create_jobseeker(self, username):
        """Helper method to create a Jobseeker"""
        user = User.objects.create_user(username=username)
        jobseeker = Jobseeker.objects.create(user=user, parsed_cv_data="Parsed resume data")
        return jobseeker

    @patch('openai.Completion.create')
    def test_resume_feedback_view_success(self, mock_openai):
        """Test case for successfully getting feedback for a resume"""
        url = reverse('resume_feedback')

        mock_openai.return_value = {
            'choices': [{'text': 'Strengths: \n- Great experience\nWeaknesses: \n- Needs improvement\nActionable Improvements: \n- Add more skills'}]
        }

        response = self.client.post(url, {
            'jobseeker_id': self.jobseeker.id,
            'job_title': 'Software Engineer'
        })

        self.assertEqual(response.status_code, 200)

        self.assertIn("Resume Feedback", response.content.decode())
        self.assertIn("Strengths", response.content.decode())
        self.assertIn("Weaknesses", response.content.decode())
        self.assertIn("Improvements", response.content.decode())

        self.assertIn("Great experience", response.content.decode())
        self.assertIn("Needs improvement", response.content.decode())
        self.assertIn("Add more skills", response.content.decode())


    def test_missing_jobseeker(self):
        """Test case when the jobseeker does not exist"""
        url = reverse('resume_feedback')
        response = self.client.post(url, {
            'jobseeker_id': 99999,  # Non-existent jobseeker
            'job_title': 'Software Engineer'
        })

        self.assertEqual(response.status_code, 404)
        self.assertIn("Jobseeker not found", response.content.decode())

    def test_missing_resume_data(self):
        """Test case when the jobseeker has no parsed resume data"""
        self.jobseeker.parsed_cv_data = ""
        self.jobseeker.save()

        url = reverse('resume_feedback')
        response = self.client.post(url, {
            'jobseeker_id': self.jobseeker.id,
            'job_title': 'Software Engineer'
        })

        self.assertEqual(response.status_code, 400)
        self.assertIn("No parsed resume data found", response.content.decode())

    def test_openai_api_failure(self):
        """Test case when OpenAI API fails"""
        with patch('openai.Completion.create') as mock_openai:
            mock_openai.side_effect = Exception("OpenAI API call failed")

            url = reverse('resume_feedback')
            response = self.client.post(url, {
                'jobseeker_id': self.jobseeker.id,
                'job_title': 'Software Engineer'
            })

        self.assertEqual(response.status_code, 500)
        self.assertIn("Error generating feedback. Please try again later.", response.content.decode())
