from django.test import TestCase
from django.urls import reverse
from django.contrib.auth.models import User
from hiring.models import Favourite, Jobseeker, JobPosting

class ViewFavouritesTestCase(TestCase):

    fixtures = [
        'hiring/tests/fixtures/users.json',
        'hiring/tests/fixtures/job_postings.json',
        'hiring/tests/fixtures/preferences.json'
        ]

    def setUp(self):
        self.jobseeker = Jobseeker.objects.first()
        self.job = JobPosting.objects.first()
        self.job2 = JobPosting.objects.get(pk=2)
        self.client.login(username="@bobsmith", password="Password123")
        Favourite.objects.create(job_seeker=self.jobseeker, job_posting=self.job)
        
        self.url = reverse('view_favourites')

    def test_view_favourites_url(self):
        self.assertEqual(self.url, '/favourites/')
    
    def test_get_view_favourite_not_logged_in(self):
        self.client.logout()
        response = self.client.get(self.url, follow=True)
        expected_redirect_url = f'{reverse('login')}?next=/favourites/'
        self.assertRedirects(response, expected_redirect_url, status_code=302, target_status_code=200)

    def test_get_view_favourites_as_not_jobseeker(self):
        self.client.logout()
        self.client.login(username="@johndoe", password='Password123')
        
        response = self.client.get(self.url, follow=True)
        expected_redirect_url = reverse('dashboard')
        self.assertRedirects(response, expected_redirect_url, status_code=302, target_status_code=200)

    def test_get_view_favourite_logged_in(self):
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed('hiring/jobposting_list.html')

        self.assertIn('favourites', response.context)
        favourites = response.context['favourites']
        self.assertEqual(len(favourites), 1)
        self.assertTrue(isinstance(favourites[0], Favourite))

    def test_get_view_favourite_multiple_favourites(self):
        Favourite.objects.create(job_seeker=self.jobseeker, job_posting=self.job2)
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed('hiring/jobposting_list.html')

        self.assertIn('favourites', response.context)
        favourites = response.context['favourites']
        self.assertEqual(len(favourites), 2)
        self.assertTrue(isinstance(favourites[0], Favourite))

    def test_get_view_favourite_with_no_favourites(self):
        Favourite.objects.filter(job_seeker=self.jobseeker).delete()
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed('hiring/jobposting_list.html')

        self.assertIn('favourites', response.context)
        favourites = response.context['favourites']
        self.assertFalse(favourites)
        self.assertContains(response, "You haven't favourited any job postings yet...")

    def test_view_favourite_does_not_show_other_jobseeker_favourites(self):
        Favourite.objects.create(job_seeker=Jobseeker.objects.get(pk=2), job_posting=self.job2)
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed('hiring/jobposting_list.html')

        self.assertIn('favourites', response.context)
        favourites = response.context['favourites']
        self.assertEqual(len(favourites), 1)
        self.assertTrue(isinstance(favourites[0], Favourite))
        self.assertEqual(favourites[0].job_posting, self.job)