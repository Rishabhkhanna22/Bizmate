import re

from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth.models import User
from django.core.files.uploadedfile import SimpleUploadedFile
from django.contrib.messages import get_messages
from django.utils.timezone import now

from hiring.models import Jobseeker, Employer, Notification, Application, Favourite, JobPosting, DaysOfWeek, RemoteOptions, JobType
from hiring.forms import JobseekerSignUpForm, EmployerSignUpForm, SearchJobseekerForm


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
    def test_roles_view(self):
        response = self.client.get(reverse('roles'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'roles.html')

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
        self.assertRedirects(response, reverse('home'))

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
        self.assertRedirects(response, reverse('home'))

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

class homeViewTests(TestCase):
    def test_home_view(self):
        user = User.objects.create_user(username='testuser', password='password')
        self.client.login(username='testuser', password='password')
        response = self.client.get(reverse('home'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'home.html')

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

    def test_jobseeker_profile_get(self):
        response = self.client.get(reverse('profile'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'profile.html')
        self.assertContains(response, 'John') 

    def test_jobseeker_profile_post(self):
        self.client.login(username='jobseeker', password='password123')
        data = {
            'first_name': 'Jane',
            'last_name': 'Smith',
            'education': 'MSc Data Science',
            'skills': 'Python, Machine Learning',
            'experience': '3 years of data science'
        }
        response = self.client.post(reverse('profile'), data)
        if response.status_code != 302:
            print("Form Errors:", response.context['form'].errors)
            print("Response Content:", response.content.decode())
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
        self.jobseeker = Jobseeker.objects.create(user=self.user, first_name="job", last_name="seeker")
        self.employer_user = User.objects.create_user(username="employer", password="pw")
        self.job_post1 = JobPosting.objects.create(title="Job", description="des", company_name="company", location="here", minimum_criteria="/", desirable_criteria="//", posted_by=self.employer_user)
        self.job_post2 = JobPosting.objects.create(title="Job", description="des", company_name="company", location="here", minimum_criteria="/", desirable_criteria="//", posted_by=self.employer_user)
        self.job_post3 = JobPosting.objects.create(title="Job", description="des", company_name="company", location="here", minimum_criteria="/", desirable_criteria="//", posted_by=self.employer_user)

        self.application1 = Application.objects.create(jobseeker=self.jobseeker, job_post=self.job_post1, status=Application.Status.APPLIED)
        self.application2 = Application.objects.create(jobseeker=self.jobseeker, job_post=self.job_post2, status=Application.Status.UNDER_REVIEW)
        self.application3 = Application.objects.create(jobseeker=self.jobseeker, job_post=self.job_post3, status=Application.Status.INTERVIEW)

    def test_application_retrieval_for_jobseeker(self):
        self.client.login(username="jobseeker1", password="pw")
        response = self.client.get("/home/")
        self.assertIn(self.application1, response.context["applications"])
        self.assertIn(self.application2, response.context["applications"])
        self.assertIn(self.application3, response.context["applications"])

    def test_application_filter_by_status(self):
        self.client.login(username="jobseeker1", password="pw")
        response = self.client.get("/home/?status=AP")
        self.assertEqual(len(response.context["applications"]), 1)
        self.assertIn(self.application1, response.context["applications"])
        self.assertNotIn(self.application2, response.context["applications"])
        self.assertNotIn(self.application3, response.context["applications"])

    def test_application_sort_oldest_first(self):
        self.client.login(username="jobseeker1", password="pw")
        response = self.client.get("/home/?sort=oldest")
        self.assertEqual(response.context["applications"][0], self.application1)

    def test_application_sort_newest_first(self):
        self.client.login(username="jobseeker1", password="pw")
        response = self.client.get("/home/")
        self.assertEqual(response.context["applications"][0], self.application3)
        response = self.client.get("/home/?sort=newest")
        self.assertEqual(response.context["applications"][0], self.application3)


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
