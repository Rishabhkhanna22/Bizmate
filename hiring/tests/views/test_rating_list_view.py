from django.test import TestCase
from django.urls import reverse
from django.contrib.auth.models import User
from hiring.models import Rating, Jobseeker, Company

class RatingListViewTestCase(TestCase):

    fixtures = [
        'hiring/tests/fixtures/users.json',
        'hiring/tests/fixtures/job_postings.json',
        'hiring/tests/fixtures/preferences.json',
    ]

    def setUp(self):
        self.url = reverse("list_rating")
        
        self.jobseeker = Jobseeker.objects.first()
        self.company = Company.objects.first()
        self.other_company = Company.objects.all()[1]
        
        self.rating = Rating.objects.create(jobseeker=self.jobseeker, company=self.company, value=2)
        self.newer_rating = Rating.objects.create(jobseeker=self.jobseeker, company=self.other_company, value=4)
        
        self.client.login(username="@bobsmith", password="Password123")

    def test_rating_list_url(self):
        self.assertEqual(self.url, "/rating/list/")

    def test_get_rating_list_logged_out(self):
        self.client.logout()
        response = self.client.get(self.url, follow=True)
        expected_redirect_url = f'{reverse("sign_in")}?next={self.url}'
        self.assertRedirects(response, expected_redirect_url, status_code=302, target_status_code=200)
        
    def test_get_rating_list(self):
        kwargs = self._get_response_and_kwargs()
        rating_list = kwargs["rating_list"]
        filter_form = kwargs["filter_form"]

        self.assertEqual(2, len(rating_list))
        self.assertEqual(self.newer_rating, rating_list[0])
        self.assertEqual(self.rating, rating_list[1])

    def test_get_rating_list_no_ratings(self):
        Rating.objects.all().delete()
        kwargs = self._get_response_and_kwargs()
        response = kwargs["response"]
        rating_list = kwargs["rating_list"]

        self.assertFalse(rating_list)
        self.assertContains(response, "No Ratings Found")

    def test_get_rating_list_sort(self):
        sort_options = ["created_at", "value", "updated_at"]
        for option in sort_options:
            kwargs = self._get_response_and_kwargs(**{"sort": option})
            rating_list = kwargs["rating_list"]

            self.assertEqual(2, len(rating_list))
            self.assertEqual(self.rating, rating_list[0])
            self.assertEqual(self.newer_rating, rating_list[1])

    def test_get_rating_list_value_gte(self):
        kwargs = self._get_response_and_kwargs(**{"value__gte": 3})
        rating_list = kwargs["rating_list"]
        
        self.assertEqual(1, len(rating_list))
        self.assertEqual(self.newer_rating, rating_list[0])

    def test_get_rating_list_value_gte_float_invalid(self):
        kwargs = self._get_response_and_kwargs(**{"value__gte": 3.5})
        rating_list = kwargs["rating_list"]
        filter_form = kwargs["filter_form"]
        
        self.assertFalse(rating_list)
        self.assertTrue(filter_form.errors["value__gte"])
        self.assertEqual(filter_form.errors["value__gte"][0], "Enter a whole number.")

    def test_get_rating_list_value_lte(self):
        kwargs = self._get_response_and_kwargs(**{"value__lte": 3})
        rating_list = kwargs["rating_list"]

        self.assertEqual(1, len(rating_list))
        self.assertEqual(self.rating, rating_list[0])

    def test_get_rating_list_value_lte_float_invalid(self):
        kwargs = self._get_response_and_kwargs(**{"value__lte": 3.5})
        rating_list = kwargs["rating_list"]
        filter_form = kwargs["filter_form"]
        
        self.assertFalse(rating_list)
        self.assertTrue(filter_form.errors["value__lte"])
        self.assertEqual(filter_form.errors["value__lte"][0], "Enter a whole number.")

    def test_get_rating_list_value_gte_is_gt_lte(self):
        kwargs = self._get_response_and_kwargs(**{"value__gte": 4, "value__lte":3})
        rating_list = kwargs["rating_list"]
        filter_form = kwargs["filter_form"]
        
        self.assertFalse(rating_list)
        self.assertTrue(filter_form.errors["value__gte"])
        self.assertEqual(filter_form.errors["value__gte"][0], "Must be less than or equal to Max Rating")
        self.assertTrue(filter_form.errors["value__lte"])
        self.assertEqual(filter_form.errors["value__lte"][0], "Must be greater than or equal to Min Rating")

    def test_get_rating_list_query_company_name_Doe(self):
        kwargs = self._get_response_and_kwargs(**{"query": "Doe"})
        rating_list = kwargs["rating_list"]

        self.assertEqual(len(rating_list), 1)
        self.assertEqual(self.rating, rating_list[0])

    def test_get_rating_list_query_company_name_Meta_wrong_case_still_valid(self):
        kwargs = self._get_response_and_kwargs(**{"query": "mETA"})
        rating_list = kwargs["rating_list"]

        self.assertEqual(len(rating_list), 1)
        self.assertEqual(self.newer_rating, rating_list[0])


    def _get_response_and_kwargs(self, **kwargs):
        response = self.client.get(self.url, kwargs)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "hiring/rating_list.html")

        self.assertIn("object_list", response.context)
        rating_list = response.context["object_list"]

        self.assertIn("form", response.context)
        filter_form = response.context["form"]
        self.assertTrue(filter_form.is_bound)

        return {"response": response, "rating_list": rating_list, "filter_form": filter_form}