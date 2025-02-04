from django.test import TestCase, SimpleTestCase
import importlib
from django.urls import reverse
from django.contrib.auth.models import User
from .models import Jobseeker, Employer
from .forms import JobseekerSignUpForm, EmployerSignUpForm, SearchJobseekerForm

class UserProfileTests(TestCase):
    def test_create_jobseeker(self):
        user = User.objects.create_user(username='jobseeker', password='password')
        jobseeker = Jobseeker.objects.create(user=user, first_name='John', last_name='Doe')
        self.assertEqual(user.username, 'jobseeker')
        self.assertEqual(jobseeker.first_name, 'John')
        self.assertEqual(jobseeker.last_name, 'Doe')
        self.assertEqual(jobseeker.get_fullname, 'John Doe')
        self.assertEqual(str(jobseeker), 'Jobseeker: John Doe')

    def test_create_employer(self):
        user = User.objects.create_user(username='employer', password='password')
        employer = Employer.objects.create(user=user, company_name='Tech Corp', about='About the company')
        self.assertEqual(user.username, 'employer')
        self.assertEqual(employer.company_name, 'Tech Corp')
        self.assertEqual(employer.about, 'About the company')
        self.assertEqual(str(employer), 'Employer: Tech Corp')

class SignUpFormTests(TestCase):
    def test_valid_jobseeker_signup_form(self):
        form_data = {
            'username': 'jobseeker',
            'password': 'password',
            'fullname': 'John Doe'
        }
        form = JobseekerSignUpForm(data=form_data)
        self.assertTrue(form.is_valid())

    def test_valid_employer_signup_form(self):
        form_data = {
            'username': 'employer',
            'password': 'password',
            'company_name': 'Tech Corp'
        }
        form = EmployerSignUpForm(data=form_data)
        self.assertTrue(form.is_valid())

    def test_invalid_jobseeker_signup_form(self):
        form_data = {
            'username': '',
            'password': 'password',
            'fullname': 'John Doe'
        }
        form = JobseekerSignUpForm(data=form_data)
        self.assertFalse(form.is_valid())

    def test_invalid_employer_signup_form(self):
        form_data = {
            'username': 'employer',
            'password': '',
            'company_name': 'Tech Corp'
        }
        form = EmployerSignUpForm(data=form_data)
        self.assertFalse(form.is_valid())

class LandingViewTests(TestCase):
    def test_landing_view(self):
        response = self.client.get(reverse('landing'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'landing.html')

class AccountTypeViewTests(TestCase):
    def test_account_type_view(self):
        response = self.client.get(reverse('account_type'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'account_type.html')

class EmployerSignUpViewTests(TestCase):
    def test_employer_signup_view_get(self):
        response = self.client.get(reverse('employer_signup'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'employer_signup.html')

    def test_employer_signup_view_post_valid(self):
        form_data = {
            'username': 'employer',
            'password': 'password',
            'company_name': 'Tech Corp'
        }
        response = self.client.post(reverse('employer_signup'), data=form_data)
        self.assertEqual(response.status_code, 302)
        self.assertTrue(User.objects.filter(username='employer').exists())
        self.assertTrue(Employer.objects.filter(user__username='employer').exists())
        self.assertRedirects(response, reverse('dashboard'))

    def test_employer_signup_view_post_invalid(self):
        form_data = {
            'username': '',
            'password': 'password',
            'company_name': 'Tech Corp'
        }
        response = self.client.post(reverse('employer_signup'), data=form_data)
        self.assertEqual(response.status_code, 200)
        self.assertFalse(User.objects.filter(username='').exists())
        self.assertFalse(Employer.objects.filter(company_name='Tech Corp').exists())

class JobseekerSignUpViewTests(TestCase):
    def test_jobseeker_signup_view_get(self):
        response = self.client.get(reverse('jobseeker_signup'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'jobseeker_signup.html')

    def test_jobseeker_signup_view_post_valid(self):
        form_data = {
            'username': 'jobseeker',
            'password': 'password',
            'fullname': 'John Doe'
        }
        response = self.client.post(reverse('jobseeker_signup'), data=form_data)
        self.assertEqual(response.status_code, 302)
        self.assertTrue(User.objects.filter(username='jobseeker').exists())
        self.assertTrue(Jobseeker.objects.filter(user__username='jobseeker').exists())
        self.assertRedirects(response, reverse('dashboard'))

    def test_jobseeker_signup_view_post_invalid(self):
        form_data = {
            'username': '',
            'password': 'password',
            'fullname': 'John Doe'
        }
        response = self.client.post(reverse('jobseeker_signup'), data=form_data)
        self.assertEqual(response.status_code, 200)
        self.assertFalse(User.objects.filter(username='').exists())
        self.assertFalse(Jobseeker.objects.filter(user__first_name='John').exists())

class DashboardViewTests(TestCase):
    def test_dashboard_view(self):
        user = User.objects.create_user(username='testuser', password='password')
        self.client.login(username='testuser', password='password')
        response = self.client.get(reverse('dashboard'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'dashboard.html')

class SearchJobseekerViewTestCase(TestCase):

    def setUp(self):
        self.employer_user = User.objects.create_user(username="employer", password="password")
        self.employer = Employer.objects.create(user=self.employer_user, company_name="Tech Corp")

        self.jobseeker1 = User.objects.create_user(username="john_doe", password="password")
        self.jobseeker_profile1 = Jobseeker.objects.create(user=self.jobseeker1, first_name="John", last_name="Doe", skills="Python", experience_level="senior", location="London", availability="full-time")

        self.jobseeker2 = User.objects.create_user(username="jane_smith", password="password")
        self.jobseeker_profile2 = Jobseeker.objects.create(user=self.jobseeker2, first_name="Jane", last_name="Smith")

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

    def test_search_jobseeker_filters_by_last_name(self):
        self.client.login(username="employer", password="password")
        response = self.client.get(self.url, {"q": "Smith"})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Jane Smith")
        self.assertNotContains(response, "John Doe")

    def test_search_jobseeker_filters_by_username(self):
        self.client.login(username="employer", password="password")
        response = self.client.get(self.url, {"q": "john_doe"})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "John Doe")
        self.assertNotContains(response, "Jane Smith")

    def test_search_jobseeker_full_name_query(self):
        self.client.login(username="employer", password="password")
        response = self.client.get(self.url, {"q": "John Doe"})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "John Doe")
        self.assertNotContains(response, "Jane Smith")

    def test_search_jobseeker_no_results(self):
        self.client.login(username="employer", password="password")
        response = self.client.get(self.url, {"q": "Michael Jackson"})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "No jobseekers found")

    def test_search_jobseeker_no_query_returns_all(self):
        self.client.login(username="employer", password="password")
        response = self.client.get(self.url, {"q": ""})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "John Doe")
        self.assertContains(response, "Jane Smith")
    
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
    
    def test_search_jobseeker_filters_by_experience_level(self):
        self.client.login(username="employer", password="password")
        response = self.client.get(self.url, {"experience_level": "senior"})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "John Doe")
        self.assertNotContains(response, "Jane Smith")

    def test_search_jobseeker_filters_by_availability(self):
        self.client.login(username="employer", password="password")
        response = self.client.get(self.url, {"availability": "full-time"})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "John Doe")
        self.assertNotContains(response, "Jane Smith")

    def test_search_jobseeker_filters_by_location(self):
        self.client.login(username="employer", password="password")
        response = self.client.get(self.url, {"location": "London"})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "John Doe")
        self.assertNotContains(response, "Jane Smith")
    
    def test_search_jobseeker_sort_by_experience(self):
        self.client.login(username="employer", password="password")
        response = self.client.get(self.url, {"sort_by": "experience"})
        self.assertEqual(response.status_code, 200)
        jobseeker_names = [jobseeker_profile.first_name for jobseeker_profile in response.context["jobseekers"]]
        self.assertEqual(jobseeker_names, ["Jane", "John"])

    def test_search_jobseeker_sort_by_name(self):
        self.client.login(username="employer", password="password")
        response = self.client.get(self.url, {"sort_by": "name"})
        self.assertEqual(response.status_code, 200)
        jobseeker_names = [jobseeker_profile.first_name for jobseeker_profile in response.context["jobseekers"]]
        self.assertEqual(jobseeker_names, ["Jane", "John"])

    def test_search_jobseeker_invalid_form(self):
        self.client.login(username="employer", password="password")
        response = self.client.get(self.url, {"experience_level": "expert"})  
        self.assertEqual(response.status_code, 200) 
        jobseekers = response.context["jobseekers"]
        self.assertIn(self.jobseeker_profile1, jobseekers)
        self.assertIn(self.jobseeker_profile2, jobseekers)

class SearchJobseekerFormTest(TestCase):
    def test_form_valid_with_all_fields(self):
        form_data = {
            "q": "John Doe",
            "skills": "Python, Django",
            "experience_level": "mid",
            "availability": "full-time",
            "location": "London",
            "sort_by": "name",
        }
        form = SearchJobseekerForm(data=form_data)
        self.assertTrue(form.is_valid())

    def test_form_valid_with_only_query(self):
        form_data = {"q": "Jane"}
        form = SearchJobseekerForm(data=form_data)
        self.assertTrue(form.is_valid())

    def test_form_valid_with_no_data(self):
        form = SearchJobseekerForm(data={})
        self.assertTrue(form.is_valid())

    def test_form_valid_with_only_skills(self):
        form_data = {"skills": "Java, Spring"}
        form = SearchJobseekerForm(data=form_data)
        self.assertTrue(form.is_valid())

    def test_form_valid_with_only_experience_level(self):
        form_data = {"experience_level": "senior"}
        form = SearchJobseekerForm(data=form_data)
        self.assertTrue(form.is_valid())

    def test_form_valid_with_only_availability(self):
        form_data = {"availability": "part-time"}
        form = SearchJobseekerForm(data=form_data)
        self.assertTrue(form.is_valid())

    def test_form_valid_with_only_location(self):
        form_data = {"location": "New York"}
        form = SearchJobseekerForm(data=form_data)
        self.assertTrue(form.is_valid())

    def test_form_valid_with_only_sort_by(self):
        form_data = {"sort_by": "experience"}
        form = SearchJobseekerForm(data=form_data)
        self.assertTrue(form.is_valid())

    def test_form_invalid_with_invalid_experience_level(self):
        form_data = {"experience_level": "expert"}
        form = SearchJobseekerForm(data=form_data)
        self.assertFalse(form.is_valid())

    def test_form_invalid_with_invalid_availability(self):
        form_data = {"availability": "contract"}
        form = SearchJobseekerForm(data=form_data)
        self.assertFalse(form.is_valid())

    def test_form_invalid_with_invalid_sort_by(self):
        form_data = {"sort_by": "salary"}
        form = SearchJobseekerForm(data=form_data)
        self.assertFalse(form.is_valid())