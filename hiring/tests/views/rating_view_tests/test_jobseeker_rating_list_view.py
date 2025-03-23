from django.test import TestCase
from django.urls import reverse
from django.contrib.auth.models import User
from hiring.models import Rating, Jobseeker, Company

class JobseekerRatingListViewTestCase(TestCase):

    fixtures = [
        'hiring/tests/fixtures/users.json',
        'hiring/tests/fixtures/job_postings.json',
        'hiring/tests/fixtures/preferences.json',
    ]

    def setUp(self):
        self.url = reverse("list_jobseeker_rating")
        
        self.jobseeker = Jobseeker.objects.first()
        self.other_jobseeker = Jobseeker.objects.all()[1]
        self.company = Company.objects.first()
        self.other_company = Company.objects.all()[1]
        
        self.rating = Rating.objects.create(jobseeker=self.jobseeker, company=self.company, value=2)
        self.newer_rating = Rating.objects.create(jobseeker=self.jobseeker, company=self.other_company, value=4)
        self.other_jobseeker_rating = Rating.objects.create(
            jobseeker=self.other_jobseeker,
            company=self.company,
            value=1
            )
        
        self.client.login(username="@bobsmith", password="Password123")

    def test_jobseeker_rating_list_url(self):
        self.assertEqual(self.url, "/jobseeker_rating/")

    def test_get_jobseeker_rating_list_logged_out(self):
        self.client.logout()
        response = self.client.get(self.url, follow=True)
        expected_redirect_url = f'{reverse("sign_in")}?next={self.url}'
        self.assertRedirects(response, expected_redirect_url, status_code=302, target_status_code=200)

    def test_get_jobseeker_rating_list_as_employer(self):
        self.client.logout()
        self.client.login(username="@johndoe", password="Password123")

        response = self.client.get(self.url, follow=True)
        expected_redirect_url = f'{reverse("home")}'
        self.assertRedirects(response, expected_redirect_url, status_code=302, target_status_code=200)
        
    def test_get_jobseeker_rating_list(self):
        kwargs = self._get_response_and_kwargs()
        rating_list = kwargs["rating_list"]
        filter_form = kwargs["filter_form"]
        title = kwargs["title"]

        self.assertEqual(2, len(rating_list))
        self.assertEqual(self.newer_rating, rating_list[0])
        self.assertEqual(self.rating, rating_list[1])

        self.assertEqual(title, "My Ratings")
        

    def test_get_jobseeker_rating_list_no_ratings(self):
        Rating.objects.all().delete()
        kwargs = self._get_response_and_kwargs()
        response = kwargs["response"]
        rating_list = kwargs["rating_list"]

        self.assertFalse(rating_list)
        self.assertContains(response, "No Ratings Found")

    def test_get_jobseeker_rating_list_as_other_jobseeker(self):
        self.client.logout()
        self.client.login(username="@thedon", password="Password123")

        kwargs = self._get_response_and_kwargs()
        rating_list = kwargs["rating_list"]
        filter_form = kwargs["filter_form"]
        title = kwargs["title"]

        self.assertEqual(1, len(rating_list))
        self.assertEqual(self.other_jobseeker_rating, rating_list[0])

        self.assertEqual(title, "My Ratings")

    def _get_response_and_kwargs(self, **kwargs):
        response = self.client.get(self.url, kwargs)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "hiring/rating_list.html")

        self.assertIn("object_list", response.context)
        rating_list = response.context["object_list"]

        self.assertIn("form", response.context)
        filter_form = response.context["form"]
        self.assertTrue(filter_form.is_bound)

        self.assertIn("title", response.context)
        title = response.context["title"]

        return {"response": response, "rating_list": rating_list, "filter_form": filter_form, "title": title}