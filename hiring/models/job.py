from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinLengthValidator


class JobPosting(models.Model):
    salary_format_choices = {
        'N': 'None',    #TODO: Add validator to check salary value is 0 if salary format is none
        'H': 'Hourly',
        'W': 'Weekly',
        'M': 'Monthly',
        'Y': 'Yearly'
    }

    title = models.CharField(max_length=50, validators=[MinLengthValidator(4)])
    # company = models.CharField(max_length=100, blank=False)
    description = models.TextField(max_length=5000)

    minimum_criteria = models.TextField()
    desirable_criteria = models.TextField()

    job_types = models.ManyToManyField("JobType", blank=True) #May work better as a single choice field
    sector = models.CharField(max_length=64)    #May work better as a choice field. Can also be optional

    remote_options = models.ManyToManyField("RemoteOptions", blank=True) #May work better as a single choice field
    location = models.CharField(max_length=100, blank=False) #May work as a many to many field or choice field too
    postcode = models.CharField(max_length=8, blank=True) #TODO: Not required if and only if remote option available. Helps in knowing distance from applicant to location.

    salary_format = models.CharField(max_length=1, choices=salary_format_choices) 
    salary = models.PositiveIntegerField()

    start_time = models.TimeField(blank=True, null=True)   #Does not need to be specified
    end_time = models.TimeField(blank=True, null=True)     #Does not need to be specified
    days_of_week = models.ManyToManyField("DaysOfWeek", blank=True)       #Optional, Can be many days of the week

    application_is_open = models.BooleanField(default=True) #True if application is still active, false if it has been filled/deleted
    created_by = models.ForeignKey(User, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.title

    def company(self):
        return self.created_by.employer.company_name


class Favourite(models.Model):
    job_seeker = models.ForeignKey("Jobseeker", on_delete=models.CASCADE)
    job_posting = models.ForeignKey(JobPosting, on_delete=models.CASCADE)
    saved_on = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('job_seeker', 'job_posting')  # Prevent duplicate favourites

    def __str__(self):
        return f"{self.job_seeker.user.username} - {self.job_posting.title}"


class Application(models.Model):
    class Status(models.TextChoices):
        APPLIED = "AP", "Applied"
        UNDER_REVIEW = "UR", "Under Review"
        INTERVIEW = "IN", "Interview Scheduled"
        OFFERED = "OF", "Offered"
        REJECTED = "RJ", "Rejected"

    jobseeker = models.ForeignKey("Jobseeker", on_delete=models.CASCADE)
    job_posting = models.ForeignKey(JobPosting, on_delete=models.CASCADE)
    status = models.CharField(max_length=2, choices=Status.choices, default=Status.APPLIED)
    applied_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    applied_on = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('jobseeker', 'job_posting')  # Prevent duplicate applications

    def __str__(self):
        return f"{self.job_seeker.user.username} - {self.job_posting.title}"
