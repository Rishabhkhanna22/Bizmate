from django.test import TestCase
from django.contrib.auth.models import User
from django.urls import reverse

from hiring.models import Jobseeker, Employer, InterviewSlot, Interview


class InterviewSchedulingTest(TestCase):
    def setUp(self):
        self.jobseeker = self.create_jobseeker('testuser')
        self.employer = self.create_employer('recruiter')
        self.slot = self.create_interview_slot(self.employer)

    def create_jobseeker(self, username):
        """Helper method to create a Jobseeker"""
        user = User.objects.create_user(username=username)
        jobseeker = Jobseeker.objects.create(user=user)
        return jobseeker

    def create_employer(self, username):
        """Helper method to create an Employer"""
        user = User.objects.create_user(username=username)
        employer = Employer.objects.create(user=user)
        return employer

    def create_interview_slot(self, employer, date='2025-04-01', time='10:00:00'):
        """Helper method to create an InterviewSlot"""
        slot = InterviewSlot.objects.create(
            recruiter=employer,
            date=date,
            time=time,
            available=True
        )
        return slot

    def test_schedule_interview_success(self):
        """Test case for successfully scheduling an interview"""
        url = reverse('schedule_interview', args=[self.jobseeker.id, self.slot.id])
        response = self.client.post(url, {'employer_id': self.employer.id})

        self.assertRedirects(response, reverse('interview_confirmation', args=[response.url.split('/')[-2]]))
        self.assert_interview_created()
        self.assert_slot_is_unavailable()

    def test_schedule_interview_slot_unavailable(self):
        """Test case when trying to schedule an interview with an unavailable slot"""
        # Make the slot unavailable
        self.slot.available = False
        self.slot.save()

        url = reverse('schedule_interview', args=[self.jobseeker.id, self.slot.id])
        response = self.client.post(url, {'employer_id': self.employer.id})

        self.assertEqual(response.status_code, 400)
        self.assertIn('Error: Slot is not available', response.content.decode())

    def test_schedule_interview_invalid_employer(self):
        """Test case when trying to schedule with an invalid employer"""
        invalid_employer_id = self.employer.id + 999  # A non-existing employer ID
        url = reverse('schedule_interview', args=[self.jobseeker.id, self.slot.id])
        response = self.client.post(url, {'employer_id': invalid_employer_id})

        self.assertEqual(response.status_code, 404)
        self.assertIn('Not Found', response.content.decode())

    def assert_interview_created(self):
        """Helper method to assert the interview was created"""
        interview = Interview.objects.get(jobseeker=self.jobseeker, slot=self.slot)
        self.assertIsNotNone(interview)
        self.assertEqual(interview.jobseeker, self.jobseeker)
        self.assertEqual(interview.slot, self.slot)

    def assert_slot_is_unavailable(self):
        """Helper method to assert the slot is marked as unavailable"""
        slot = InterviewSlot.objects.get(id=self.slot.id)
        self.assertFalse(slot.available)
