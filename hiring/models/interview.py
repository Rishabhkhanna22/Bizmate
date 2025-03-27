from django.db import models
from hiring.models.user import Employer, Jobseeker  # Importing Employer model
from hiring.models.job import JobPosting  # Assuming you already have JobPosting

class InterviewSlot(models.Model):
    recruiter = models.ForeignKey(Employer, on_delete=models.CASCADE)  # Link to Employer model
    date = models.DateField()  # Interview date
    time = models.TimeField()  # Interview time
    available = models.BooleanField(default=True)  # Slot availability

    def __str__(self):
        return f'{self.recruiter.company_name} - {self.date} {self.time}'

class Interview(models.Model):
    jobseeker = models.ForeignKey(Jobseeker, on_delete=models.CASCADE)  # Link to Jobseeker
    employer = models.ForeignKey(Employer, on_delete=models.CASCADE)  # Link to Employer
    slot = models.ForeignKey(InterviewSlot, on_delete=models.CASCADE)  # Link to InterviewSlot
    scheduled_time = models.DateTimeField()  # DateTime for when the interview is scheduled
    status = models.CharField(max_length=20, default="Scheduled")  # Status of the interview (Scheduled, Completed, etc.)

    def __str__(self):
        return f"Interview for {self.jobseeker.user.username} with {self.employer.company_name} on {self.scheduled_time}"
