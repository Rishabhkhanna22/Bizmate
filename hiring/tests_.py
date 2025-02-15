import re

from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth.models import User
from django.core.files.uploadedfile import SimpleUploadedFile
from django.contrib.messages import get_messages
from django.utils.timezone import now

from hiring.models import Jobseeker, Employer, Notification, Application, Favourite, JobPosting, DaysOfWeek, RemoteOptions, JobType
from hiring.forms import JobseekerSignUpForm, EmployerSignUpForm, SearchJobseekerForm


class UserProfileTests(TestCase):
    def test_create_jobseeker(self):
        user = User.objects.create_user(username='jobseeker', password='password', first_name='John', last_name='Doe')
        jobseeker = Jobseeker.objects.create(user=user)
        self.assertEqual(user.username, 'jobseeker')
        self.assertEqual(user.first_name, 'John')
        self.assertEqual(user.last_name, 'Doe')
        self.assertEqual(jobseeker._get_fullname, 'John Doe')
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

class SearchJobseekerFormTest(TestCase):
    def test_form_valid_with_all_fields(self):
        form_data = {
            "q": "John Doe",
            "skills": "Python, Django",
            "experience": "NotApple",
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

    def test_form_valid_with_only_experience(self):
        form_data = {"experience": "NotApple"}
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

    def test_form_invalid_with_invalid_availability(self):
        form_data = {"availability": "contract"}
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
            availability="full-time"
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

class NotificationsViewTests(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(username='john', password='password')
        self.url = reverse('notifications')

        self.read_notification1 = Notification.objects.create(
            recipient=self.user,
            type="Read Notification 1",
            is_read=True
        )
        self.read_notification2 = Notification.objects.create(
            recipient=self.user,
            type="Read Notification 2",
            is_read=True
        )

        self.unread_notification1 = Notification.objects.create(
            recipient=self.user,
            type="Unread Notification 1",
            is_read=False
        )
        self.unread_notification2 = Notification.objects.create(
            recipient=self.user,
            type="Unread Notification 2",
            is_read=False
        )

    def test_notifications_view_logged_in(self):
        self.client.login(username='john', password='password')
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'notifications.html')

        read_notifications = list(response.context['read_notifications'])
        unread_notifications = list(response.context['unread_notifications'])

        self.assertEqual(len(read_notifications), 2)
        self.assertEqual(len(unread_notifications), 2)
        self.assertIn(self.read_notification1, read_notifications)
        self.assertIn(self.read_notification2, read_notifications)
        self.assertIn(self.unread_notification1, unread_notifications)
        self.assertIn(self.unread_notification2, unread_notifications)

class change_notification_to_read_View_Tests(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(username='john', password='password')

        self.notification = Notification.objects.create(
            recipient=self.user,
            type="Test Notification",
            is_read=False
        )

        self.url = reverse('change_notification_to_read', args=[self.notification.id])

    def test_post_request_marks_notification_as_read(self):
        self.client.login(username='john', password='password')
        response = self.client.post(self.url)

        self.assertEqual(response.status_code, 302)
        self.assertRedirects(response, reverse('notifications'))

        self.notification.refresh_from_db()
        self.assertTrue(self.notification.is_read)

    def test_get_request_does_not_mark_notification_as_read(self):

        self.client.login(username='john', password='password')
        response = self.client.get(self.url)

        self.assertEqual(response.status_code, 302)
        self.assertRedirects(response, reverse('notifications'))

        self.notification.refresh_from_db()
        self.assertFalse(self.notification.is_read)

    def test_invalid_notification_returns_404(self):
        self.client.login(username='john', password='password')
        invalid_url = reverse('change_notification_to_read', kwargs={'notification_id': 9999})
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

    def test_jobseeker_edit_profile_get(self):
        response = self.client.get(reverse('edit_profile'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'edit_profile.html')
        self.assertContains(response, 'John') 

    def test_jobseeker_edit_profile_post(self):
        self.client.login(username='jobseeker', password='password123')
        data = {
            'first_name': 'Jane',
            'last_name': 'Smith',
            'education': 'MSc Data Science',
            'skills': 'Python, Machine Learning',
            'experience': '3 years of data science'
        }
        response = self.client.post(reverse('edit_profile'), data)
        if response.status_code != 302:
            print("Form Errors:", response.context['form'].errors)
            print("Response Content:", response.content.decode())
        self.assertEqual(response.status_code, 302)  
        self.jobseeker_profile.refresh_from_db()
        self.assertEqual(self.jobseeker_profile.first_name, 'Jane')
        self.assertEqual(self.jobseeker_profile.education, 'MSc Data Science')

    def test_employer_edit_profile_get(self):
        self.client.login(username='employer', password='password123')
        response = self.client.get(reverse('edit_profile'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'edit_profile.html')
        self.assertContains(response, 'TechCorp')
    
    def test_employer_edit_profile_post(self):
        self.client.login(username='employer', password='password123')
        data = {
            'company_name': 'NewTechCorp',
            'about': 'A tech company'
        }
        response = self.client.post(reverse('edit_profile'), data)
        self.assertEqual(response.status_code, 302)  
        self.employer_profile.refresh_from_db()
        self.assertEqual(self.employer_profile.company_name, 'NewTechCorp')
        self.assertEqual(self.employer_profile.about, 'A tech company')

    def test_edit_profile_no_profile_redirect(self):
        user_without_profile = User.objects.create_user(username='no_profile_user', password='password123')
        self.client.login(username='no_profile_user', password='password123')
        response = self.client.get(reverse('edit_profile'))
        self.assertEqual(response.status_code, 302)
        self.assertRedirects(response, reverse('dashboard'))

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
        response = self.client.post(reverse('edit_profile'), data, format='multipart')
        if response.status_code != 302:
            print("CV Upload Form Errors:", response.context['form'].errors)  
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
        response = self.client.get("/dashboard/")
        self.assertContains(response, "Applied")

class FavouriteTests(TestCase):
    def setUp(self):
        # Create a test user (job seeker)
        self.user = User.objects.create_user(username='testuser', password='testpass123')
        self.job_seeker = Jobseeker.objects.create(user=self.user, education="Test Education", work_experience="Test Experience", skills="Test Skills")

        # Create a test job posting
        self.job_posting = JobPosting.objects.create(
            title="Test JobListing",
            description="Test Description",
            company_name="Test Company",
            location="Test Location",
            minimum_criteria="Test Minimum Criteria",
            desirable_criteria="Test Desirable Criteria",
            created_by=self.user
        )

        # Set up the client and log in the user
        self.client = Client()
        self.client.login(username='testuser', password='testpass123')

    def test_add_to_favourites(self):
        # Log in the user
        self.client.login(username='testuser', password='testpass123')

        # Add the job to favourites
        response = self.client.post(reverse('add_to_favourites', args=[self.job_posting.id]))

        # Check if the job was added to favourites
        self.assertEqual(response.status_code, 302)  # Redirect status code
        self.assertTrue(Favourite.objects.filter(job_seeker=self.job_seeker, job_posting=self.job_posting).exists())

    def test_remove_from_favourites(self):
        # Log in the user
        self.client.login(username='testuser', password='testpass123')

        # Add the job to favourites first
        Favourite.objects.create(job_seeker=self.job_seeker, job_posting=self.job_posting)

        # Remove the job from favourites
        response = self.client.post(reverse('remove_from_favourites', args=[self.job_posting.id]))

        # Check if the job was removed from favourites
        self.assertEqual(response.status_code, 302)  # Redirect status code
        self.assertFalse(Favourite.objects.filter(job_seeker=self.job_seeker, job_posting=self.job_posting).exists())

    def test_view_favourites(self):
        # Log in the user
        self.client.login(username='testuser', password='testpass123')

        # Add a job to favourites
        Favourite.objects.create(job_seeker=self.job_seeker, job_posting=self.job_posting)

        # Access the favourites page
        response = self.client.get(reverse('view_favourites'))

        # Check if the favourites page loads correctly
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.job_posting.title)

    def test_job_detail_view(self):
        # Access the job detail page
        response = self.client.get(reverse('job_detail', args=[self.job_posting.id]))

        # Check if the response is successful
        self.assertEqual(response.status_code, 200)

        # Check if the correct template is used
        self.assertTemplateUsed(response, 'job_detail.html')

        # Check if the job details are passed to the template
        self.assertEqual(response.context['job'], self.job_posting)

    def test_job_detail_view_invalid_job_id(self):
        # Try to access a job that doesn't exist
        response = self.client.get(reverse('job_detail', args=[999]))  # Invalid job ID
        self.assertEqual(response.status_code, 404)

    def test_add_to_favourites_unauthenticated(self):
        # Log out the user
        self.client.logout()

        # Try to add a job to favourites without being logged in
        response = self.client.post(reverse('add_to_favourites', args=[self.job_posting.id]))
        self.assertEqual(response.status_code, 302)  # Should redirect to login page

    def test_apply_for_job_unauthenticated(self):
        # Log out the user
        self.client.logout()

        # Try to apply for a job without being logged in
        response = self.client.post(reverse('apply_for_job', args=[self.job_posting.id]))
        self.assertEqual(response.status_code, 302)  # Should redirect to login page

    def test_job_seeker_favourite_jobs(self):
        # Add a job to favourites
        Favourite.objects.create(job_seeker=self.job_seeker, job_posting=self.job_posting)

        # Check if the job is in the job seeker's favourite jobs
        self.assertIn(self.job_posting, self.job_seeker.favourite_jobs)

    def test_job_seeker_applied_jobs(self):
        # Apply for a job
        Application.objects.create(job_seeker=self.job_seeker, job_posting=self.job_posting)

        # Check if the job is in the job seeker's applied jobs
        self.assertIn(self.job_posting, self.job_seeker.applied_jobs)

    def test_job_detail_template_content(self):
        # Log in the user
        self.client.login(username='testuser', password='testpass123')

        # Access the job detail page
        response = self.client.get(reverse('job_detail', args=[self.job_posting.id]))

        # Check if the job title is in the rendered template
        self.assertContains(response, self.job_posting.title)

        # Check if the company name is in the rendered template
        self.assertContains(response, self.job_posting.company_name)

    def test_favourites_template_content(self):
        # Log in the user
        self.client.login(username='testuser', password='testpass123')

        # Add a job to favourites
        Favourite.objects.create(job_seeker=self.job_seeker, job_posting=self.job_posting)

        # Access the favourites page
        response = self.client.get(reverse('view_favourites'))

        # Check if the job title is in the rendered template
        self.assertContains(response, self.job_posting.title)

class JobseekerModelTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username="jobseeker1", password="password123"
        )
        self.jobseeker = Jobseeker.objects.create(user=self.user, name="John Doe")

    def test_jobseeker_creation(self):
        self.assertEqual(self.jobseeker.user.username, "jobseeker1")
        self.assertEqual(self.jobseeker.name, "John Doe")

    def test_jobseeker_str(self):
        str(self.jobseeker)
        self.assertEqual(str(self.jobseeker), "John Doe")


class EmployerModelTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username="employer1", password="password123"
        )
        self.employer = Employer.objects.create(user=self.user, name="Tech Corp")

    def test_employer_creation(self):
        self.assertEqual(self.employer.user.username, "employer1")
        self.assertEqual(self.employer.name, "Tech Corp")

    def test_save_jobseeker(self):
        jobseeker_user = User.objects.create_user(
            username="jobseeker2", password="password123"
        )
        jobseeker = Jobseeker.objects.create(user=jobseeker_user, name="Jane Doe")

        self.employer.saved_jobseekers.add(jobseeker)
        self.assertIn(jobseeker, self.employer.saved_jobseekers.all())


class DaysOfWeekModelTest(TestCase):
    def test_days_of_week_creation(self):
        monday = DaysOfWeek.objects.create(day="MO")
        self.assertEqual(monday.day, "MO")


class RemoteOptionsModelTest(TestCase):
    def test_remote_option_creation(self):
        remote = RemoteOptions.objects.create(choice="R")
        self.assertEqual(remote.choice, "R")


class JobTypesModelTest(TestCase):
    def test_job_type_creation(self):
        job_type = JobType.objects.create(name="FT")
        self.assertEqual(job_type.name, "FT")


class JobModelTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username="employer", password="password123"
        )
        self.job = JobPosting.objects.create(
            title="Software Engineer",
            company="Tech Corp",
            description="Develop software applications.",
            sector="IT",
            location="New York",
            postcode="10001",
            salary_format="Y",
            salary=120000,
            created_by=self.user,
        )

    def test_job_creation(self):
        self.assertEqual(self.job.title, "Software Engineer")
        self.assertEqual(self.job.company, "Tech Corp")
        self.assertEqual(self.job.salary, 120000)
        self.assertTrue(self.job.application_is_open)

    def test_job_types_relation(self):
        full_time = JobType.objects.create(name="FT")
        self.job.job_types.add(full_time)
        self.assertIn(full_time, self.job.job_types.all())

    def test_remote_options_relation(self):
        remote = RemoteOptions.objects.create(choice="R")
        self.job.remote_options.add(remote)
        self.assertIn(remote, self.job.remote_options.all())

    def test_days_of_week_relation(self):
        monday = DaysOfWeek.objects.create(day="MO")
        self.job.days_of_week.add(monday)
        self.assertIn(monday, self.job.days_of_week.all())


class ApplicationModelTest(TestCase):
    def setUp(self):
        self.employer_user = User.objects.create_user(
            username="employer", password="password123"
        )
        self.jobseeker_user = User.objects.create_user(
            username="jobseeker", password="password123"
        )
        self.job = JobPosting.objects.create(
            title="Software Engineer",
            company="Tech Corp",
            description="Develop software applications.",
            sector="IT",
            location="New York",
            postcode="10001",
            salary_format="Y",
            salary=120000,
            created_by=self.employer_user,
        )
        self.application = Application.objects.create(
            job=self.job, applicant=self.jobseeker_user, status="P"
        )

    def test_application_creation(self):
        self.assertEqual(self.application.job.title, "Software Engineer")
        self.assertEqual(self.application.applicant.username, "jobseeker")
        self.assertEqual(self.application.status, "P")

    def test_application_status_update(self):
        self.application.status = "A"
        self.application.save()
        self.assertEqual(self.application.status, "A")

class ApplicationModelTest(TestCase):
    
    def setUp(self):
        self.user = User.objects.create_user(username="testuser", password="password")
        self.job = JobPosting.objects.create(title="Test JobPosting", description="JobPosting Description", created_by=self.user)
    
    def test_create_application(self):
        application = Application.objects.create(
            job=self.job,
            applicant=self.user,
            resume=None,
            cover_letter="I am a great fit for this job."
        )
        self.assertEqual(application.job, self.job)
        self.assertEqual(application.applicant, self.user)
        self.assertEqual(application.status, 'P')
        self.assertEqual(application.cover_letter, "I am a great fit for this job.")
    
    def test_application_status_choices(self):
        application = Application.objects.create(
            job=self.job,
            applicant=self.user,
            status='A'
        )
        self.assertEqual(application.status, 'A')
        with self.assertRaises(ValueError):
            Application.objects.create(job=self.job, applicant=self.user, status='X')
    
    def test_application_resume(self):
        application = Application.objects.create(
            job=self.job,
            applicant=self.user,
            resume=None
        )
        self.assertIsNone(application.resume)
    
    def test_application_cover_letter(self):
        application = Application.objects.create(
            job=self.job,
            applicant=self.user,
            cover_letter="Cover letter text"
        )
        self.assertEqual(application.cover_letter, "Cover letter text")
    
    def test_application_foreign_keys(self):
        application = Application.objects.create(
            job=self.job,
            applicant=self.user
        )
        self.assertEqual(application.job, self.job)
        self.assertEqual(application.applicant, self.user)
    
    def test_delete_job_cascade(self):
        application = Application.objects.create(
            job=self.job,
            applicant=self.user
        )
        self.assertEqual(Application.objects.count(), 1)
        self.job.delete()
        self.assertEqual(Application.objects.count(), 0)
    
    def test_application_creation_without_resume(self):
        application = Application.objects.create(
            job=self.job,
            applicant=self.user
        )
        self.assertIsNone(application.resume)
    
    def test_application_default_status(self):
        application = Application.objects.create(
            job=self.job,
            applicant=self.user
        )
        self.assertEqual(application.status, 'P')
    
    def test_application_str_method(self):
        application = Application.objects.create(
            job=self.job,
            applicant=self.user
        )
        self.assertEqual(str(application), f"Application for {self.job.title} by {self.user.username}")
    
    def test_application_ordering(self):
        app1 = Application.objects.create(job=self.job, applicant=self.user, applied_at=now())
        app2 = Application.objects.create(job=self.job, applicant=self.user, applied_at=now())
        applications = Application.objects.all()
        self.assertEqual(applications[0], app2)  # Newest first
        self.assertEqual(applications[1], app1)
    
    def test_application_blank_cover_letter(self):
        application = Application.objects.create(job=self.job, applicant=self.user, cover_letter="")
        self.assertEqual(application.cover_letter, "")
    
    def test_application_blank_status(self):
        application = Application.objects.create(job=self.job, applicant=self.user)
        self.assertEqual(application.status, 'P')  # Default value applied
