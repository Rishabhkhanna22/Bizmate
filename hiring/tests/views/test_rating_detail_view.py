from django.test import TestCase
from django.urls import reverse
from django.contrib.auth.models import User

from hiring.forms import RatingForm
from hiring.models import Company, Rating, Jobseeker

class RatingDetailViewTestCase(TestCase):

    fixtures = [
        'hiring/tests/fixtures/users.json',
        'hiring/tests/fixtures/job_postings.json',
        'hiring/tests/fixtures/preferences.json',
    ]

    def setUp(self):
        self.client.login(username='@bobsmith', password='Password123')
        self.jobseeker = Jobseeker.objects.first()
        self.company = Company.objects.first()
        self.rating = Rating.objects.create(
            jobseeker=self.jobseeker,
            company=self.company,
            value=3
        )
        self.url = reverse('rating_view', args=[self.rating.pk])
        

    def test_rating_detail_view_url(self):
        self.assertEqual(self.url, f'/rating/{self.rating.pk}/view/')

    def test_get_rating_detail_view(self):
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'hiring/rating_detail.html')
        
        self.assertIn('object', response.context)
        rating = response.context['object']
        self.assertTrue(isinstance(rating, Rating))
        self.assertEqual(rating, self.rating)

    def test_get_rating_detail_logged_out(self):
        self.client.logout()

        response = self.client.get(self.url, follow=True)
        expected_redirect_url = f'/sign_in/?next={self.url}'
        self.assertRedirects(response, expected_redirect_url, status_code=302, target_status_code=200)

    def test_get_rating_detail_as_employer(self):
        self.client.logout()
        self.client.login(username="@johndoe", password='Password123')

        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'hiring/rating_detail.html')
        
        self.assertIn('object', response.context)
        rating = response.context['object']
        self.assertTrue(isinstance(rating, Rating))
        self.assertEqual(rating, self.rating)

    def test_get_rating_detail_as_admin_user(self):
        self.client.logout()
        self.client.login(username="@admin", password='Password123')

        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'hiring/rating_detail.html')
        
        self.assertIn('object', response.context)
        rating = response.context['object']
        self.assertTrue(isinstance(rating, Rating))
        self.assertEqual(rating, self.rating)

    def test_get_with_invalid_rating_id(self):
        response = self.client.get(reverse('rating_view', args=[100]))
        self.assertEqual(response.status_code, 404)