from django.test import TestCase
from django.urls import reverse
from django.contrib.auth.models import User


from hiring.models import Jobseeker, Employer, Availability, Location

class SearchJobseekerViewTestCase(TestCase):
    fixtures = [
        'hiring/tests/fixtures/users.json',
        'hiring/tests/fixtures/preferences.json',
    ]

    def setUp(self):
        self.employer_user = User.objects.create_user(username="employer", password="password")
        self.employer = Employer.objects.first()

        self.full_time = Availability.objects.get(name="FT")
        self.part_time = Availability.objects.get(name="PT")
        self.london = Location.objects.get(code=8)
        self.remote = Location.objects.get(code=1)


        self.jobseeker1 = Jobseeker.objects.first()
        Jobseeker.objects.filter(pk=1).update(
            location=self.london,
            availability=self.full_time,
            skills="Python, Java",
            experience="NotApple"
        )

        #self.jobseeker1 = User.objects.create_user(username="bob_smith", password="password", first_name = "John", last_name="Doe")
        #self.jobseeker_profile1 = Jobseeker.objects.create(user=self.jobseeker1, skills="Python, Java", experience="NotApple", location=self.london, availability=self.full_time)

        self.jobseeker2 = User.objects.create_user(username="jane_smith", password="password", first_name="Jane", last_name="Smith")
        self.jobseeker_profile2 = Jobseeker.objects.create(user=self.jobseeker2, location=self.remote, availability=self.part_time)

        self.url = reverse("search_jobseeker")
        self.client.login(username="@johndoe", password="Password123")

    def test_url(self):
        self.assertEqual(self.url, '/search_jobseeker/')

    def test_redirect_if_not_employer(self):
        self.client.logout()
        self.client.login(username="@bobsmith", password='Password123')
        response = self.client.get(self.url, follow=True)
        
        expected_redirect_url = reverse('dashboard')
        self.assertRedirects(response, expected_redirect_url, status_code=302, target_status_code=200)
    
    def test_search_jobseeker_accessible_by_employer(self):
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "search_jobseeker.html")

    def test_search_jobseeker_filters_by_first_name(self):
        response = self.client.get(self.url, {"q": "Bob"})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Bob Smith")
        self.assertNotContains(response, "Jane Smith")
        self.assertTemplateUsed(response, "search_jobseeker.html")

    def test_search_jobseeker_filters_by_last_name(self):
        response = self.client.get(self.url, {"q": "Smith"})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Jane Smith")
        self.assertContains(response, "Bob Smith")
        self.assertTemplateUsed(response, "search_jobseeker.html")

    def test_search_jobseeker_filters_by_username(self):
        response = self.client.get(self.url, {"q": "@bobsmith"})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Bob Smith")
        self.assertNotContains(response, "Jane Smith")
        self.assertTemplateUsed(response, "search_jobseeker.html")

    def test_search_jobseeker_full_name_query(self):
        response = self.client.get(self.url, {"q": "Bob Smith"})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Bob Smith")
        self.assertNotContains(response, "Jane Smith")
        self.assertTemplateUsed(response, "search_jobseeker.html")

    def test_search_jobseeker_no_results(self):
        response = self.client.get(self.url, {"q": "Michael Jackson"})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "No jobseekers found")
        self.assertTemplateUsed(response, "search_jobseeker.html")

    def test_search_jobseeker_no_query_returns_all(self):
        response = self.client.get(self.url, {"q": ""})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Bob Smith")
        self.assertContains(response, "Jane Smith")
        self.assertTemplateUsed(response, "search_jobseeker.html")

    def test_search_jobseeker_filters_by_skills(self):
        response = self.client.get(self.url, {"skills":"Python"})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Bob Smith")
        self.assertNotContains(response, "Jane Smith")
        self.assertTemplateUsed(response, "search_jobseeker.html")

    def test_search_jobseeker_filters_by_experience(self):
        response = self.client.get(self.url, {"experience": "NotApple"})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Bob Smith")
        self.assertNotContains(response, "Jane Smith")
        self.assertTemplateUsed(response, "search_jobseeker.html")

    def test_search_jobseeker_filters_by_availability(self):
        response = self.client.get(self.url, {"availability": self.full_time.id})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Bob Smith")
        self.assertNotContains(response, "Jane Smith")
        self.assertTemplateUsed(response, "search_jobseeker.html")

    def test_search_jobseeker_filters_by_location(self):
        response = self.client.get(self.url, {"location": self.london.id})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Bob Smith")
        self.assertNotContains(response, "Jane Smith")
        self.assertTemplateUsed(response, "search_jobseeker.html")

    def test_search_jobseeker_sort_by_name(self):
        response = self.client.get(self.url, {"sort_by": "name"})
        self.assertEqual(response.status_code, 200)
        jobseeker_names = [jobseeker.user.first_name for jobseeker in response.context["jobseekers"]]
        self.assertEqual(jobseeker_names, ["Bob", "Jane"])
        self.assertTemplateUsed(response, "search_jobseeker.html")
    
    def test_search_jobseeker_sort_by_availability(self):
        response = self.client.get(self.url, {"sort_by": "availability"})
        self.assertEqual(response.status_code, 200)
        jobseeker_names = [jobseeker.user.first_name for jobseeker in response.context["jobseekers"]]
        self.assertEqual(jobseeker_names, ["Jane", "Bob"])
        self.assertTemplateUsed(response, "search_jobseeker.html")
    
    def test_search_jobseeker_shows_all_jobseekers_for_invalid_form(self):
        response = self.client.get(self.url, {"availability": "invalid-availability"})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Bob Smith")
        self.assertContains(response, "Jane Smith")
        self.assertTemplateUsed(response, "search_jobseeker.html")
    
    def test_search_jobseeker_partial_name_match(self):
        response = self.client.get(self.url, {"q": "Bo"})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Bob Smith")
        self.assertNotContains(response, "Jane Smith")
        self.assertTemplateUsed(response, "search_jobseeker.html")
    
    def test_search_jobseeker_case_insensitive_search(self):
        response = self.client.get(self.url, {"q": "bOB"})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Bob Smith")
        self.assertTemplateUsed(response, "search_jobseeker.html")
    
    def test_search_jobseeker_invalid_availability(self):
        response = self.client.get(self.url, {"availability": "invalid"})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Bob Smith")
        self.assertContains(response, "Jane Smith")
        self.assertTemplateUsed(response, "search_jobseeker.html")
    
    def test_search_jobseeker_filters_by_empty_availability(self):
        response = self.client.get(self.url, {"availability": ""})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Bob Smith")
        self.assertContains(response, "Jane Smith")
        self.assertTemplateUsed(response, "search_jobseeker.html")

    def test_search_jobseeker_filters_by_empty_query(self):
        response = self.client.get(self.url, {"q": "   "})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Bob Smith")
        self.assertContains(response, "Jane Smith")
        self.assertTemplateUsed(response, "search_jobseeker.html")
    
    def test_search_jobseeker_multiple_skills(self):
        response = self.client.get(self.url, {"skills": "Python, Java"})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Bob Smith")
        self.assertTemplateUsed(response, "search_jobseeker.html")
    
    def test_search_jobseeker_invalid_sort_by(self):
        response = self.client.get(self.url, {"sort_by": "invalid"})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Bob Smith")
        self.assertContains(response, "Jane Smith")
        self.assertTemplateUsed(response, "search_jobseeker.html")