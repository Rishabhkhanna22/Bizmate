from django.test import TestCase
from django.urls import reverse
from django.contrib.auth.models import User


from hiring.models import Jobseeker, Employer

class SearchJobseekerViewTestCase(TestCase):

    def setUp(self):
        self.employer_user = User.objects.create_user(username="employer", password="password")
        self.employer = Employer.objects.create(user=self.employer_user, company_name="Tech Corp")

        self.jobseeker1 = User.objects.create_user(username="john_doe", password="password")
        self.jobseeker_profile1 = Jobseeker.objects.create(user=self.jobseeker1, first_name="John", last_name="Doe", skills="Python, Java", experience="NotApple", location="London", availability="full-time")

        self.jobseeker2 = User.objects.create_user(username="jane_smith", password="password")
        self.jobseeker_profile2 = Jobseeker.objects.create(user=self.jobseeker2, first_name="Jane", last_name="Smith", availability="part-time")

        self.url = reverse("search_jobseeker")

    def test_search_jobseeker_accessible_by_employer(self):
        self.client.login(username="employer", password="password")
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "search_jobseeker.html")

    def test_search_jobseeker_filters_by_first_name(self):
        self.client.login(username="employer", password="password")
        response = self.client.get(self.url, {"q": "John"})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "John Doe")
        self.assertNotContains(response, "Jane Smith")
        self.assertTemplateUsed(response, "search_jobseeker.html")

    def test_search_jobseeker_filters_by_last_name(self):
        self.client.login(username="employer", password="password")
        response = self.client.get(self.url, {"q": "Smith"})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Jane Smith")
        self.assertNotContains(response, "John Doe")
        self.assertTemplateUsed(response, "search_jobseeker.html")

    def test_search_jobseeker_filters_by_username(self):
        self.client.login(username="employer", password="password")
        response = self.client.get(self.url, {"q": "john_doe"})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "John Doe")
        self.assertNotContains(response, "Jane Smith")
        self.assertTemplateUsed(response, "search_jobseeker.html")

    def test_search_jobseeker_full_name_query(self):
        self.client.login(username="employer", password="password")
        response = self.client.get(self.url, {"q": "John Doe"})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "John Doe")
        self.assertNotContains(response, "Jane Smith")
        self.assertTemplateUsed(response, "search_jobseeker.html")

    def test_search_jobseeker_no_results(self):
        self.client.login(username="employer", password="password")
        response = self.client.get(self.url, {"q": "Michael Jackson"})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "No jobseekers found")
        self.assertTemplateUsed(response, "search_jobseeker.html")

    def test_search_jobseeker_no_query_returns_all(self):
        self.client.login(username="employer", password="password")
        response = self.client.get(self.url, {"q": ""})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "John Doe")
        self.assertContains(response, "Jane Smith")
        self.assertTemplateUsed(response, "search_jobseeker.html")

    def test_search_jobseeker_redirects_to_dashboard_for_non_employer(self):
        self.client.login(username="john_doe", password="password")
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 302)

    def test_search_jobseeker_filters_by_skills(self):
        self.client.login(username="employer", password="password")
        response = self.client.get(self.url, {"skills":"Python"})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "John Doe")
        self.assertNotContains(response, "Jane Smith")
        self.assertTemplateUsed(response, "search_jobseeker.html")

    def test_search_jobseeker_filters_by_experience(self):
        self.client.login(username="employer", password="password")
        response = self.client.get(self.url, {"experience": "NotApple"})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "John Doe")
        self.assertNotContains(response, "Jane Smith")
        self.assertTemplateUsed(response, "search_jobseeker.html")

    def test_search_jobseeker_filters_by_availability(self):
        self.client.login(username="employer", password="password")
        response = self.client.get(self.url, {"availability": "full-time"})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "John Doe")
        self.assertNotContains(response, "Jane Smith")
        self.assertTemplateUsed(response, "search_jobseeker.html")

    def test_search_jobseeker_filters_by_location(self):
        self.client.login(username="employer", password="password")
        response = self.client.get(self.url, {"location": "London"})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "John Doe")
        self.assertNotContains(response, "Jane Smith")
        self.assertTemplateUsed(response, "search_jobseeker.html")

    def test_search_jobseeker_sort_by_name(self):
        self.client.login(username="employer", password="password")
        response = self.client.get(self.url, {"sort_by": "name"})
        self.assertEqual(response.status_code, 200)
        jobseeker_names = [jobseeker_profile.first_name for jobseeker_profile in response.context["jobseekers"]]
        self.assertEqual(jobseeker_names, ["Jane", "John"])
        self.assertTemplateUsed(response, "search_jobseeker.html")
    
    def test_search_jobseeker_sort_by_availability(self):
        self.client.login(username="employer", password="password")
        response = self.client.get(self.url, {"sort_by": "availability"})
        self.assertEqual(response.status_code, 200)
        jobseeker_names = [jobseeker_profile.first_name for jobseeker_profile in response.context["jobseekers"]]
        self.assertEqual(jobseeker_names, ["Jane", "John"])
        self.assertTemplateUsed(response, "search_jobseeker.html")
    
    def test_search_jobseeker_shows_all_jobseekers_for_invalid_form(self):
        self.client.login(username="employer", password="password")
        response = self.client.get(self.url, {"availability": "invalid-availability"})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "John Doe")
        self.assertContains(response, "Jane Smith")
        self.assertTemplateUsed(response, "search_jobseeker.html")
    
    def test_search_jobseeker_partial_name_match(self):
        self.client.login(username="employer", password="password")
        response = self.client.get(self.url, {"q": "Jo"})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "John Doe")
        self.assertNotContains(response, "Jane Smith")
        self.assertTemplateUsed(response, "search_jobseeker.html")
    
    def test_search_jobseeker_case_insensitive_search(self):
        self.client.login(username="employer", password="password")
        response = self.client.get(self.url, {"q": "jOhN"})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "John Doe")
        self.assertTemplateUsed(response, "search_jobseeker.html")
    
    def test_search_jobseeker_invalid_availability(self):
        self.client.login(username="employer", password="password")
        response = self.client.get(self.url, {"availability": "invalid"})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "John Doe")
        self.assertContains(response, "Jane Smith")
        self.assertTemplateUsed(response, "search_jobseeker.html")
    
    def test_search_jobseeker_filters_by_empty_availability(self):
        self.client.login(username="employer", password="password")
        response = self.client.get(self.url, {"availability": ""})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "John Doe")
        self.assertContains(response, "Jane Smith")
        self.assertTemplateUsed(response, "search_jobseeker.html")
    
    def test_search_jobseeker_partial_location_match(self):
        self.client.login(username="employer", password="password")
        response = self.client.get(self.url, {"location": "Lon"})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "John Doe")
        self.assertTemplateUsed(response, "search_jobseeker.html")

    def test_search_jobseeker_filters_by_empty_query(self):
        self.client.login(username="employer", password="password")
        response = self.client.get(self.url, {"q": "   "})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "John Doe")
        self.assertContains(response, "Jane Smith")
        self.assertTemplateUsed(response, "search_jobseeker.html")
    
    def test_search_jobseeker_multiple_skills(self):
        self.client.login(username="employer", password="password")
        response = self.client.get(self.url, {"skills": "Python, Java"})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "John Doe")
        self.assertTemplateUsed(response, "search_jobseeker.html")
    
    def test_search_jobseeker_invalid_sort_by(self):
        self.client.login(username="employer", password="password")
        response = self.client.get(self.url, {"sort_by": "invalid"})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "John Doe")
        self.assertContains(response, "Jane Smith")
        self.assertTemplateUsed(response, "search_jobseeker.html")