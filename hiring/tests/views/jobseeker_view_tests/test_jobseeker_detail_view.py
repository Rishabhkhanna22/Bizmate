from django.test import TestCase
from django.urls import reverse
from django.contrib.auth.models import User
from hiring.models import Availability, Location, Jobseeker

class JobseekerDetailsViewTestCase(TestCase):
    fixtures = [
        'hiring/tests/fixtures/users.json',
        'hiring/tests/fixtures/preferences.json',
    ]

    def setUp(self):
        self.jobseeker = Jobseeker.objects.first()                          #@bobsmith - Jobseeker
        self.url = reverse('jobseeker_details', args=[1])
        self.client.login(username="@johndoe", password="Password123")      #@johndoe - Employer
        
        full_time = Availability.objects.get(name="FT")
        london = Location.objects.get(code=8)
        self.jobseeker.availability = full_time
        self.jobseeker.location = london
        self.jobseeker.save()

    def test_url(self):
        self.assertEqual(self.url, '/jobseeker/1/')

    def test_jobseeker_details_view(self):
        response = self.client.get(self.url)

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'hiring/jobseeker_detail.html')
        self.assertContains(response, "Worked as a banana farmer")
        self.assertContains(response, "Collecting Bananas")
        self.assertContains(response, "London")
        self.assertContains(response, "Full-Time")

    def test_invalid_jobseeker_id(self):
        response = self.client.get(reverse('jobseeker_details', args=[1000]))
        self.assertEqual(response.status_code, 404)

    def test_redirect_when_not_logged_in(self):
        self.client.logout()
        response = self.client.get(self.url, follow=True)
        expected_redirect_url = f'{reverse('sign_in')}?next={self.url}'
        self.assertRedirects(response, expected_redirect_url, status_code=302, target_status_code=200)
    
    def test_get_context(self):
        response = self.client.get(self.url)

        self.assertIn('saved_jobseeker_ids', response.context)
