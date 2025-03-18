from django.test import TestCase
from django.urls import reverse
from hiring.models import Notification, JobPosting, Jobseeker
from django.contrib.messages import get_messages

class SendInviteViewTestCase(TestCase):

    fixtures = [
        'hiring/tests/fixtures/users.json',
        'hiring/tests/fixtures/job_postings.json',
        'hiring/tests/fixtures/preferences.json'
    ]

    def setUp(self):
        self.client.login(username="@johndoe", password="Password123")
        self.url = reverse('send_job_invite', kwargs={'jobseeker_id':1, 'job_id':1})

    def test_send_invite_url(self):
        self.assertEqual(self.url, '/send_job_invite/1/1/')
    
    def test_get_send_invite_not_logged_in(self):
        self.client.logout()
        response = self.client.get(self.url, follow=True)
        expected_redirect_url = f'{reverse('login')}?next={self.url}'
        self.assertRedirects(response, expected_redirect_url, status_code=302, target_status_code=200)
    
    def test_get_send_invite_as_not_employer(self):
        self.client.logout()
        self.client.login(username="@bobsmith", password='Password123')
        
        response = self.client.get(self.url, follow=True)
        expected_redirect_url = reverse('dashboard')
        self.assertRedirects(response, expected_redirect_url, status_code=302, target_status_code=200)

    def test_redirects_if_get_request(self):
        response = self.client.get(self.url, follow=True)
        expected_redirect_url = reverse('invite_job_for_jobseeker', args=[1])
        self.assertRedirects(response, expected_redirect_url, status_code=302, target_status_code=200)
    
    def test_post_send_invite(self):
        before_count = Notification.objects.count()
        
        response = self.client.post(self.url, follow=True)
        expected_redirect_url = reverse('search_jobseeker')
        self.assertRedirects(response, expected_redirect_url, status_code=302, target_status_code=200)

        after_count = Notification.objects.count()
        self.assertEqual(after_count, before_count + 1)

        job = JobPosting.objects.first()
        jobseeker = Jobseeker.objects.first()
        messages = list(get_messages(response.wsgi_request))
        self.assertTrue(any(f"Invitation for '{job.title}' sent to {jobseeker.user.username}!" 
                        in str(message) for message in messages))
        
        self.assertEqual(before_count + 1, Notification.objects.count())

    def test_invalid_jobseeker_id(self):
        response = self.client.post(reverse('send_job_invite', args=[1000, 1]), follow=True)
        self.assertEqual(response.status_code, 404)

    def test_invalid_job_id(self):
        response = self.client.post(reverse('send_job_invite', args=[1, 1000]), follow=True)
        self.assertEqual(response.status_code, 404)


    