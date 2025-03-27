from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinLengthValidator


class JobPosting(models.Model):
    """Model for Job Posting"""

    # Job Posting Fields
    title = models.CharField(max_length=50, validators=[MinLengthValidator(4)])
    company = models.ForeignKey("Company", on_delete=models.CASCADE)
    description = models.TextField(max_length=5000)
    salary = models.PositiveIntegerField()

    sector = models.ForeignKey("Sector", on_delete=models.SET_NULL, null=True, blank=True)
    availabilities = models.ManyToManyField("Availability", blank=True)
    location = models.ForeignKey("Location", on_delete=models.SET_NULL, null=True, blank=False)

    minimum_criteria = models.ForeignKey("Education", on_delete=models.SET_NULL, null=True, blank=True, related_name="jobs_available")
    desired_criteria = models.ForeignKey("Education", on_delete=models.SET_NULL, null=True, blank=True, related_name="jobs_wanted")

    application_is_open = models.BooleanField(default=True)
    created_by = models.ForeignKey(User, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.title


class Favourite(models.Model):
    """Model for Favourite Job Postings"""

    # Favourite Fields
    job_seeker = models.ForeignKey("Jobseeker", on_delete=models.CASCADE)
    job_posting = models.ForeignKey(JobPosting, on_delete=models.CASCADE)
    saved_on = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('job_seeker', 'job_posting')  # Prevent duplicate favourites

    def __str__(self):
        return f"{self.job_seeker.user.username} - {self.job_posting.title}"


class Application(models.Model):
    """Model for Job Applications"""
    class Status(models.TextChoices):
        """Choices for Application Status"""
        APPLIED = "AP", "Applied"
        UNDER_REVIEW = "UR", "Under Review"
        INTERVIEW = "IN", "Interview Scheduled"
        OFFERED = "OF", "Offered"
        REJECTED = "RJ", "Rejected"

    # Application Fields
    jobseeker = models.ForeignKey("Jobseeker", on_delete=models.CASCADE)
    job_posting = models.ForeignKey(JobPosting, on_delete=models.CASCADE)
    status = models.CharField(max_length=2, choices=Status.choices, default=Status.APPLIED)
    applied_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    interview_date = models.DateField(null=True, blank=True, verbose_name="Interview Date")
    interview_time = models.TimeField(null=True, blank=True, verbose_name="Interview Time")
    interview_location = models.CharField(max_length=255, null=True, blank=True, verbose_name="Interview Location")
    interview_link = models.URLField(null=True, blank=True, verbose_name="Interview Link")

    class Meta:
        unique_together = ('jobseeker', 'job_posting')  # Prevent duplicate applications

    def __str__(self):
        return f"{self.jobseeker.user.username} - {self.job_posting.title}"
