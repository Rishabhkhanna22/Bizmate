from django.test import TestCase
from django.urls import reverse
from django.contrib.auth.models import User


from hiring.models import Jobseeker, Employer, Availabilities, Location

class SearchJobseekerViewTestCase(TestCase):
    fixtures = [
        'hiring/tests/fixtures/users.json',
        'hiring/tests/fixtures/preferences.json',
    ]

    def setUp(self):
        self.employer_user = User.objects.create_user(username="employer", password="password")
        self.employer = Employer.objects.first()

        self.full_time = Availabilities.objects.get(name="FT")
        self.part_time = Availabilities.objects.get(name="PT")
        self.london = Location.objects.get(code=8)
        self.remote = Location.objects.get(code=1)


        self.jobseeker1 = Jobseeker.objects.first()
        Jobseeker.objects.filter(pk=1).update(
            location=self.london,
            availabilities=self.full_time,
            skills="Python, Java",
            experience="NotApple"
        )
        
        self.jobseeker2 = Jobseeker.objects.get(pk=2)
        Jobseeker.objects.filter(pk=2).update(
            location=self.remote,
            availabilities=self.part_time
        )

        self.url = reverse("search_jobseeker")
        self.client.login(username="@johndoe", password="Password123")

    def test_url(self):
        self.assertEqual(self.url, '/search_jobseeker/')

    def test_redirect_if_not_employer(self):
        self.client.logout()
        self.client.login(username="@bobsmith", password='Password123')
        response = self.client.get(self.url, follow=True)
        
        expected_redirect_url = reverse('home')
        self.assertRedirects(response, expected_redirect_url, status_code=302, target_status_code=200)
    
    def test_search_jobseeker_accessible_by_employer(self):
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "hiring/jobseeker_list.html")

    def test_search_jobseeker_filters_by_first_name(self):
        response = self.client.get(self.url, {"query": "Bob"})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Bob Smith")
        self.assertNotContains(response, "The Don")
        self.assertTemplateUsed(response, "hiring/jobseeker_list.html")

    def test_search_jobseeker_filters_by_last_name(self):
        response = self.client.get(self.url, {"query": "Smith"})
        self.assertEqual(response.status_code, 200)
        self.assertNotContains(response, "The Don")
        self.assertContains(response, "Bob Smith")
        self.assertTemplateUsed(response, "hiring/jobseeker_list.html")

    def test_search_jobseeker_filters_by_username(self):
        response = self.client.get(self.url, {"query": "@bobsmith"})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Bob Smith")
        self.assertNotContains(response, "The Don")
        self.assertTemplateUsed(response, "hiring/jobseeker_list.html")

    def test_search_jobseeker_full_name_query(self):
        response = self.client.get(self.url, {"query": "Bob Smith"})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Bob Smith")
        self.assertNotContains(response, "The Don")
        self.assertTemplateUsed(response, "hiring/jobseeker_list.html")

    def test_search_jobseeker_no_results(self):
        response = self.client.get(self.url, {"query": "Michael Jackson"})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "No jobseekers found")
        self.assertTemplateUsed(response, "hiring/jobseeker_list.html")

    def test_search_jobseeker_no_query_returns_all(self):
        response = self.client.get(self.url, {"query": ""})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Bob Smith")
        self.assertContains(response, "The Don")
        self.assertTemplateUsed(response, "hiring/jobseeker_list.html")

    def test_search_jobseeker_filters_by_skills(self):
        response = self.client.get(self.url, {"skills":"Python"})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Bob Smith")
        self.assertNotContains(response, "The Don")
        self.assertTemplateUsed(response, "hiring/jobseeker_list.html")

    def test_search_jobseeker_filters_by_experience(self):
        response = self.client.get(self.url, {"experience": "NotApple"})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Bob Smith")
        self.assertNotContains(response, "The Don")
        self.assertTemplateUsed(response, "hiring/jobseeker_list.html")

    def test_search_jobseeker_filters_by_availabilities(self):
        response = self.client.get(self.url, {"availabilities": self.full_time.id})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Bob Smith")
        self.assertNotContains(response, "The Don")
        self.assertTemplateUsed(response, "hiring/jobseeker_list.html")

    def test_search_jobseeker_filters_by_location(self):
        response = self.client.get(self.url, {"location": self.london.id})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Bob Smith")
        self.assertNotContains(response, "The Don")
        self.assertTemplateUsed(response, "hiring/jobseeker_list.html")

    def test_search_jobseeker_sort_by_name(self):
        response = self.client.get(self.url, {"sort_by": "name"})
        self.assertEqual(response.status_code, 200)
        jobseeker_names = [jobseeker.user.first_name for jobseeker in response.context["jobseekers"]]
        self.assertEqual(jobseeker_names, ["Bob", "The"])
        self.assertTemplateUsed(response, "hiring/jobseeker_list.html")
    
    def test_search_jobseeker_sort_by_availabilities(self):
        response = self.client.get(self.url, {"sort_by": "availabilities"})
        self.assertEqual(response.status_code, 200)
        jobseeker_names = [jobseeker.user.first_name for jobseeker in response.context["jobseekers"]]
        self.assertEqual(jobseeker_names, ["The", "Bob"])
        self.assertTemplateUsed(response, "hiring/jobseeker_list.html")
    
    def test_search_jobseeker_partial_name_match(self):
        response = self.client.get(self.url, {"query": "Bo"})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Bob Smith")
        self.assertNotContains(response, "The Don")
        self.assertTemplateUsed(response, "hiring/jobseeker_list.html")
    
    def test_search_jobseeker_case_insensitive_search(self):
        response = self.client.get(self.url, {"query": "bOB"})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Bob Smith")
        self.assertTemplateUsed(response, "hiring/jobseeker_list.html")
    
    def test_search_jobseeker_filters_by_empty_availabilities(self):
        response = self.client.get(self.url, {"availabilities": ""})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Bob Smith")
        self.assertContains(response, "The Don")
        self.assertTemplateUsed(response, "hiring/jobseeker_list.html")

    def test_search_jobseeker_filters_by_empty_query(self):
        response = self.client.get(self.url, {"query": "   "})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Bob Smith")
        self.assertContains(response, "The Don")
        self.assertTemplateUsed(response, "hiring/jobseeker_list.html")
    
    def test_search_jobseeker_multiple_skills(self):
        response = self.client.get(self.url, {"skills": "Python, Java"})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Bob Smith")
        self.assertTemplateUsed(response, "hiring/jobseeker_list.html")
    
    def test_search_jobseeker_invalid_sort_by(self):
        response = self.client.get(self.url, {"sort_by": "invalid"})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Bob Smith")
        self.assertContains(response, "The Don")
        self.assertTemplateUsed(response, "hiring/jobseeker_list.html")