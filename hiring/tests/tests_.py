import re

from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth.models import User
from django.core.files.uploadedfile import SimpleUploadedFile
from django.contrib.messages import get_messages
from django.utils.timezone import now

from hiring.models import Jobseeker, Employer, Notification, Application, Favourite, JobPosting, DaysOfWeek, RemoteOptions, JobType
from hiring.forms import JobseekerSignUpForm, EmployerSignUpForm, SearchJobseekerForm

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

