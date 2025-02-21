from django.test import TestCase
from django.urls import reverse
from django.contrib.auth.models import User

from hiring.models import Availability, Location


from hiring.models import Jobseeker

class JobseekerDetailsView(TestCase):
    fixtures = [
        'hiring/tests/fixtures/preferences.json',
    ]

    def setUp(self):
        self.jobseeker1 = User.objects.create_user(username="john_doe", password="password", first_name = "John", last_name="Doe")
        full_time = Availability.objects.get(name="FT")
        london = Location.objects.get(code=8)
        self.jobseeker_profile1 = Jobseeker.objects.create(user=self.jobseeker1, skills="Python, Java", experience="NotApple", location=london, availability=full_time)

    def test_jobseeker_details_view(self):
        self.client.login(username="john_doe", password="password") 
        response = self.client.get(reverse('jobseeker_details', args=[self.jobseeker_profile1.id]))

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'jobseeker_details.html')
        self.assertContains(response, "John Doe")
        self.assertContains(response, "London")
        self.assertContains(response, "Full-Time")
    