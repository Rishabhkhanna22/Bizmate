from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth.models import User
from django.core.files.uploadedfile import SimpleUploadedFile
from .models import Jobseeker, Employer, Notification, Application, Favourite, JobPosting, DaysOfWeek, RemoteOptions, JobType, JobListing
from .forms import JobseekerSignUpForm, EmployerSignUpForm, SearchJobseekerForm
from django.contrib.messages import get_messages
from django.utils.timezone import now
import re


class SearchJobseekerViewTestCase(TestCase):

    def setUp(self):
        self.employer_user = User.objects.create_user(username="employer", password="password")
        self.employer = Employer.objects.create(user=self.employer_user, company_name="Tech Corp")

        self.jobseeker1 = User.objects.create_user(username="john_doe", password="password")
        self.jobseeker_profile1 = Jobseeker.objects.create(user=self.jobseeker1, first_name="John", last_name="Doe", skills="Python", experience_level="senior", location="London", availabilities="full-time")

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

    def test_search_jobseeker_redirects_to_home_for_non_employer(self):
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

    def test_search_jobseeker_filters_by_availabilities(self):
        self.client.login(username="employer", password="password")
        response = self.client.get(self.url, {"availabilities": "full-time"})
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
            "availabilities": "full-time",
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

    def test_form_valid_with_only_availabilities(self):
        form_data = {"availabilities": "part-time"}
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

    def test_form_invalid_with_invalid_availabilities(self):
        form_data = {"availabilities": "contract"}
        form = SearchJobseekerForm(data=form_data)
        self.assertFalse(form.is_valid())

    def test_form_invalid_with_invalid_sort_by(self):
        form_data = {"sort_by": "salary"}
        form = SearchJobseekerForm(data=form_data)
        self.assertFalse(form.is_valid())

class SendInviteViewTests(TestCase):

    def setUp(self):
        self.employer_user = User.objects.create_user(username="employer", password="password")
        self.employer = Employer.objects.create(
            user=self.employer_user,
            company_name="Test Company",
            about="Company for Tests"
        )

        self.jobseeker_user = User.objects.create_user(username="jobseeker", password="password")
        self.jobseeker = Jobseeker.objects.create(
            user=self.jobseeker_user,
            first_name="John",
            last_name="Doe",
            skills="Java",
            experience_level="senior",
            location="London",
            availabilities="full-time"
        )

        self.url = reverse('send_invite', args=[self.jobseeker.id])

    def test_send_invite_get_redirects(self):
        self.client.login(username="employer", password="password")
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 302)
        self.assertRedirects(response, reverse('search_jobseeker'))

    def test_send_invite_post_creates_notification(self):
        self.client.login(username="employer", password="password")
        response = self.client.post(self.url)
        self.assertEqual(response.status_code, 302)
        self.assertRedirects(response, reverse('search_jobseeker'))
        notification = Notification.objects.get(recipient=self.jobseeker_user)
        expected_message = f"{self.employer.company_name} invites you to apply for a position."
        self.assertEqual(notification.type, expected_message)

    def test_send_invite_post_contains_success_message(self):
        self.client.login(username="employer", password="password")
        response = self.client.post(self.url, follow=True)
        messages = list(get_messages(response.wsgi_request))
        self.assertTrue(any("Invitation sent!" in str(message) for message in messages))

    def test_send_invite_invalid_method_redirects(self):
        self.client.login(username="employer", password="password")
        response = self.client.put(self.url)
        self.assertEqual(response.status_code, 302)
        self.assertRedirects(response, reverse('search_jobseeker'))

    def test_send_invite_invalid_jobseeker_returns_404(self):
        self.client.login(username="employer", password="password")
        invalid_url = reverse('send_invite', kwargs={'jobseeker_id': 9999})
        response = self.client.post(invalid_url)
        self.assertEqual(response.status_code, 404)


class ProfileEditTests(TestCase):
    def setUp(self):
        self.client = Client()
        self.jobseeker_user = User.objects.create_user(username='jobseeker', password='password123')
        self.jobseeker_profile = Jobseeker.objects.create(
            user=self.jobseeker_user,
            first_name='John',
            last_name='Doe',
            education='BSc Computer Science',
            skills='Python, Django',
            experience='2 years of software development'
        )
        self.employer_user = User.objects.create_user(username='employer', password='password123')
        self.employer_profile = Employer.objects.create(
            user=self.employer_user,
            company_name='TechCorp',
            about='A leading software company'
    )
        self.client.login(username='jobseeker', password='password123')

    def test_jobseeker_profile_get(self):
        response = self.client.get(reverse('profile'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'profile.html')
        self.assertContains(response, 'John') 

    def test_jobseeker_profile_post(self):
        data = {
            'first_name': 'Jane',
            'last_name': 'Smith',
            'education': 'MSc Data Science',
            'skills': 'Python, Machine Learning',
            'experience': '3 years of data science'
        }
        response = self.client.post(reverse('profile'), data)
        self.assertEqual(response.status_code, 302)  
        self.jobseeker_profile.refresh_from_db()  
        self.assertEqual(self.jobseeker_profile.first_name, 'Jane')
        self.assertEqual(self.jobseeker_profile.education, 'MSc Data Science')

    def test_employer_profile_get(self):
        self.client.login(username='employer', password='password123')
        response = self.client.get(reverse('profile'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'profile.html')
        self.assertContains(response, 'TechCorp')
    
    def test_employer_profile_post(self):
        self.client.login(username='employer', password='password123')
        data = {
            'company_name': 'NewTechCorp',
            'about': 'A tech company'
        }
        response = self.client.post(reverse('profile'), data)
        self.assertEqual(response.status_code, 302)  
        self.employer_profile.refresh_from_db()
        self.assertEqual(self.employer_profile.company_name, 'NewTechCorp')
        self.assertEqual(self.employer_profile.about, 'A tech company')

    def test_profile_no_profile_redirect(self):
        user_without_profile = User.objects.create_user(username='no_profile_user', password='password123')
        self.client.login(username='no_profile_user', password='password123')
        response = self.client.get(reverse('profile'))
        self.assertEqual(response.status_code, 302)
        self.assertRedirects(response, reverse('home'))

    def test_jobseeker_upload_cv(self):
        cv_file = SimpleUploadedFile("resume.pdf", b"dummy content", content_type="application/pdf")
        data = {
            'first_name': 'John',
            'last_name': 'Doe',
            'education': 'BSc Computer Science',
            'skills': 'Python, Django',
            'experience': '2 years of software development',
            'cv_file': cv_file
        }
        response = self.client.post(reverse('profile'), data, format='multipart')
        self.assertEqual(response.status_code, 302) 
        self.jobseeker_profile.refresh_from_db()
        self.assertIsNotNone(self.jobseeker_profile.cv_file)
        self.assertTrue(self.jobseeker_profile.cv_file.name.endswith('.pdf'))

    def test_jobseeker_download_cv(self):
        self.jobseeker_profile.cv_file = SimpleUploadedFile("resume.pdf", b"dummy content", content_type="application/pdf")
        self.jobseeker_profile.save()
        response = self.client.get(reverse('download_cv'))
        self.assertEqual(response.status_code, 200)
        content_disposition = response['Content-Disposition']
        filename_match = re.search(r'filename="(.+)"', content_disposition)
        self.assertIsNotNone(filename_match, "Filename not found in Content-Disposition header")
        downloaded_filename = filename_match.group(1)
        self.assertTrue(downloaded_filename.endswith('.pdf'))

    def test_download_cv_no_file(self):
        response = self.client.get(reverse('download_cv'))
        self.assertEqual(response.status_code, 404)
        self.assertContains(response, "No CV uploaded", status_code=404)
        
class ApplicationTests(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(username="jobseeker1", password="pw")
        self.jobseeker = Jobseeker.objects.create(user=self.user, name="jobseeker1")

        self.application = Application.objects.create(
            jobseeker=self.jobseeker,
            status=Application.Status.APPLIED
        )

    def test_application_retrieval_for_jobseeker(self):
        self.client.login(username="jobseeker1", password="pw")
        response = self.client.get("/home/")
        self.assertContains(response, "Applied")
