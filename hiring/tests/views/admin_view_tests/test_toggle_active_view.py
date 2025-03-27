from django.test import TestCase
from django.urls import reverse
from django.contrib.auth.models import User
from django.contrib.messages import get_messages

from hiring.models import Employer, Jobseeker

class ToggleActiveViewTestCase(TestCase):
    """Activate/Deactivate instance of user view"""

    fixtures = [
        'hiring/tests/fixtures/users.json',
        'hiring/tests/fixtures/job_postings.json',
        'hiring/tests/fixtures/preferences.json',
    ]

    def setUp(self):
        self.client.login(username='@admin', password='Password123')
    
    def test_deactivate_jobseeker_instance(self):
        self.url = reverse('toggle_active', args=[Jobseeker.objects.first().user.id, 'deactivate'])

        jobseekers_before_count = Jobseeker.objects.filter(user__is_active=True).count()
        users_before_count = User.objects.filter(is_active=True).count()

        response = self.client.post(self.url)
        self.assertEqual(response.status_code, 302)
        self.assertRedirects(response, '/search_jobseeker/')

        jobseekers_after_count = Jobseeker.objects.filter(user__is_active=True).count()
        users_after_count = User.objects.filter(is_active=True).count()

        self.assertEqual(users_before_count, users_after_count+1)
        self.assertEqual(jobseekers_before_count, jobseekers_after_count+1)

        messages = list(get_messages(response.wsgi_request))
        self.assertEqual(len(messages), 1)
        self.assertEqual(str(messages[0]), 'User made inactive')
    
    def test_deactivate_employer_instance(self):
        self.url = reverse('toggle_active', args=[Employer.objects.first().user.id, 'deactivate'])

        employers_before_count = Employer.objects.filter(user__is_active=True).count()
        users_before_count = User.objects.filter(is_active=True).count()

        response = self.client.post(self.url)
        self.assertEqual(response.status_code, 302)
        self.assertRedirects(response, '/employers/')

        employers_after_count = Employer.objects.filter(user__is_active=True).count()
        users_after_count = User.objects.filter(is_active=True).count()

        self.assertEqual(users_before_count, users_after_count+1)
        self.assertEqual(employers_before_count, employers_after_count+1)

        messages = list(get_messages(response.wsgi_request))
        self.assertEqual(len(messages), 1)
        self.assertEqual(str(messages[0]), 'User made inactive')
    
    def test_activate_jobseeker_instance(self):
        self.url = reverse('toggle_active', args=[Jobseeker.objects.last().user.id, 'activate'])

        jobseekers_before_count = Jobseeker.objects.filter(user__is_active=True).count()
        users_before_count = User.objects.filter(is_active=True).count()

        response = self.client.post(self.url)
        self.assertEqual(response.status_code, 302)
        self.assertRedirects(response, '/search_jobseeker/')

        jobseekers_after_count = Jobseeker.objects.filter(user__is_active=True).count()
        users_after_count = User.objects.filter(is_active=True).count()

        self.assertEqual(users_before_count+1, users_after_count)
        self.assertEqual(jobseekers_before_count+1, jobseekers_after_count)

        messages = list(get_messages(response.wsgi_request))
        self.assertEqual(len(messages), 1)
        self.assertEqual(str(messages[0]), 'User made active')
    
    def test_activate_employer_instance(self):
        self.url = reverse('toggle_active', args=[Employer.objects.last().user.id, 'activate'])

        employers_before_count = Employer.objects.filter(user__is_active=True).count()
        users_before_count = User.objects.filter(is_active=True).count()

        response = self.client.post(self.url)
        self.assertEqual(response.status_code, 302)
        self.assertRedirects(response, '/employers/')

        employers_after_count = Employer.objects.filter(user__is_active=True).count()
        users_after_count = User.objects.filter(is_active=True).count()

        self.assertEqual(users_before_count+1, users_after_count)
        self.assertEqual(employers_before_count+1, employers_after_count)

        messages = list(get_messages(response.wsgi_request))
        self.assertEqual(len(messages), 1)
        self.assertEqual(str(messages[0]), 'User made active')
    
    def test_deactivate_non_existent_user_instance_invalid(self):
        self.url = reverse('toggle_active', args=[9999, 'deactivate'])

        users_before_count = User.objects.count()

        response = self.client.post(self.url)
        self.assertEqual(response.status_code, 404)

        users_after_count = User.objects.count()

        self.assertEqual(users_before_count, users_after_count)
    
    def test_activate_non_existent_user_instance_invalid(self):
        self.url = reverse('toggle_active', args=[9999, 'activate'])

        users_before_count = User.objects.count()

        response = self.client.post(self.url)
        self.assertEqual(response.status_code, 404)

        users_after_count = User.objects.count()

        self.assertEqual(users_before_count, users_after_count)
    
    def test_invalid_for_jobseeker(self):
        self.client.logout()
        self.client.login(username='@bobsmith', password='Password123')

        self.url = reverse('toggle_active', args=[Employer.objects.first().user.id, 'deactivate'])

        response = self.client.post(self.url)
        self.assertEqual(response.status_code, 302)
        self.assertRedirects(response, '/home/')
    
    def test_invalid_for_employer(self):
        self.client.logout()
        self.client.login(username='@johndoe', password='Password123')

        self.url = reverse('toggle_active', args=[Employer.objects.first().user.id, 'deactivate'])

        response = self.client.post(self.url)
        self.assertEqual(response.status_code, 302)
        self.assertRedirects(response, '/home/')
    
    def test_get_activate_jobseeker_instance_invalid(self):
        self.url = reverse('toggle_active', args=[Jobseeker.objects.last().user.id, 'activate'])

        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 302)
        self.assertRedirects(response, '/admin_dashboard/')
    
    def test_get_activate_employer_instance_invalid(self):
        self.url = reverse('toggle_active', args=[Employer.objects.last().user.id, 'activate'])

        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 302)
        self.assertRedirects(response, '/admin_dashboard/')
    
    def test_get_deactivate_jobseeker_instance_invalid(self):
        self.url = reverse('toggle_active', args=[Jobseeker.objects.last().user.id, 'deactivate'])

        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 302)
        self.assertRedirects(response, '/admin_dashboard/')
    
    def test_get_deactivate_employer_instance_invalid(self):
        self.url = reverse('toggle_active', args=[Employer.objects.last().user.id, 'deactivate'])

        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 302)
        self.assertRedirects(response, '/admin_dashboard/')
