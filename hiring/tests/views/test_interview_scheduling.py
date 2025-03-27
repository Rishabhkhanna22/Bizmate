from django.test import TestCase
from django.contrib.auth.models import User
from django.urls import reverse
from hiring.models import Jobseeker, Employer, InterviewSlot, Interview, Company, JobPosting, Application

class InterviewSchedulingTest(TestCase):
    def setUp(self):
        # Create test users with passwords
        self.jobseeker_user = User.objects.create_user(
            username='jobseeker',
            password='testpass123',
            email='jobseeker@test.com'
        )
        self.employer_user = User.objects.create_user(
            username='employer',
            password='testpass123',
            email='employer@test.com'
        )

        # Create company
        self.company = Company.objects.create(name="Test Company")

        # Create jobseeker and employer
        self.jobseeker = Jobseeker.objects.create(user=self.jobseeker_user)
        self.employer = Employer.objects.create(user=self.employer_user, company_name=self.company)

        # Create job posting
        self.job_posting = JobPosting.objects.create(
            title="Test Job",
            company=self.company,
            description="Test description",
            salary=1000,
            created_by=self.employer_user
        )

        # Create application
        self.application = Application.objects.create(
            jobseeker=self.jobseeker,
            job_posting=self.job_posting
        )

        # Create available slot
        self.slot = InterviewSlot.objects.create(
            recruiter=self.employer,
            date='2025-04-01',
            time='10:00:00',
            available=True
        )

        # Login as employer
        self.client.login(username='employer', password='testpass123')

    def test_schedule_interview_success(self):
        """Test successful interview scheduling"""
        url = reverse('schedule', args=[self.application.id])
        response = self.client.post(url, {
            'employer_id': self.employer.id,
            'slot_id': self.slot.id
        }, follow=True)

        # Check redirect happened
        self.assertEqual(response.status_code, 200)  # Because we followed

        # Check interview was created
        interview = Interview.objects.first()
        self.assertIsNotNone(interview)
        self.assertEqual(interview.jobseeker, self.jobseeker)
        self.assertEqual(interview.employer, self.employer)

        # Check slot is now unavailable
        self.slot.refresh_from_db()
        self.assertFalse(self.slot.available)

    def test_schedule_interview_slot_unavailable(self):
        """Test scheduling with unavailable slot"""
        self.slot.available = False
        self.slot.save()

        url = reverse('schedule', args=[self.application.id])
        response = self.client.post(url, {
            'employer_id': self.employer.id,
            'slot_id': self.slot.id
        })

        self.assertEqual(response.status_code, 400)
        self.assertIn("Slot is not available", response.content.decode())

    def test_schedule_interview_invalid_employer(self):
        """Test scheduling with invalid employer"""
        invalid_id = self.employer.id + 999  # Non-existent ID

        url = reverse('schedule', args=[self.application.id])
        response = self.client.post(url, {
            'employer_id': invalid_id,
            'slot_id': self.slot.id
        })

        # Now will properly return 404
        self.assertEqual(response.status_code, 404)
        # If you want to check the message, you'll need to customize your 404 template

    def test_schedule_interview_missing_parameters(self):
        """Test scheduling an interview with missing parameters"""
        url = reverse('schedule', args=[self.application.id])

        # Missing employer_id
        response = self.client.post(url, {'slot_id': self.slot.id})
        self.assertEqual(response.status_code, 400)
        self.assertIn("Missing required parameters", response.content.decode())

        # Missing slot_id
        response = self.client.post(url, {'employer_id': self.employer.id})
        self.assertEqual(response.status_code, 400)
        self.assertIn("Missing required parameters", response.content.decode())


    def test_available_slots_invalid_employer(self):
        """Test available_slots view with an invalid employer ID"""
        url = reverse('available_slots', args=[999])  # Non-existent employer ID
        response = self.client.get(url)
        self.assertEqual(response.status_code, 404)


    def test_available_slots_no_slots(self):
        """Test available slots when employer has no available slots"""
        self.slot.available = False
        self.slot.save()
        url = reverse('available_slots', args=[self.employer.id])
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.context['slots']), 0)
