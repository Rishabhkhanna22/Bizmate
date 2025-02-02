from django.db import models
from django.contrib.auth.models import User

class Jobseeker(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    name = models.CharField(max_length=100)

class Employer(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    name = models.CharField(max_length=100)

class Application(models.Model):
    class Status(models.TextChoices):
        APPLIED = "AP", "Applied"
        UNDER_REVIEW = "UR", "Under Review"
        INTERVIEW = "IN", "Interview Scheduled"
        OFFERED = "OF", "Offered"
        REJECTED = "RJ", "Rejected"

    jobseeker = models.ForeignKey(Jobseeker, on_delete=models.CASCADE)
    # job = models.ForeignKey(Job, on_delete=models.CASCADE)
    status = models.CharField(max_length=2, choices=Status.choices, default=Status.APPLIED)
    applied_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    # def __str__(self):
    #     return f"{self.jobseeker.get_fullname} - {self.job.company} {self.job.title} ({self.get_status_display()})"