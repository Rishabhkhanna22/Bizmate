from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinLengthValidator
from django.utils.translation import gettext_lazy as _


class Jobseeker(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    name = models.CharField(max_length=100)

    def __str__(self):
        return self.name


class Employer(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    name = models.CharField(max_length=100)
    saved_jobseekers = models.ManyToManyField(
        Jobseeker, related_name="saved_by_employers"
    )


class DaysOfWeek(models.Model):
    DAYS_OF_WEEK_CHOICES = [
        ("MO", "Monday"),
        ("TU", "Tuesday"),
        ("WE", "Wednesday"),
        ("TH", "Thursday"),
        ("FR", "Friday"),
        ("SA", "Saturday"),
        ("SU", "Sunday"),
    ]
    day = models.CharField(max_length=2, choices=DAYS_OF_WEEK_CHOICES, default="MO")


class RemoteOptions(models.Model):
    REMOTE_CHOICES = [
        ("R", "Remote"),
        ("H", "Hybrid"),
        ("O", "On-Site"),
    ]
    choice = models.CharField(max_length=1, choices=REMOTE_CHOICES, default="R")


class JobTypes(models.Model):
    class Types(models.TextChoices):
        FULL_TIME = "FT", _("Full-Time")
        PART_TIME = "PT", _("Part-Time")
        INTERNSHIP = "IN", _("Internship")
        PLACEMENT = "PM", _("Placement")
        GRADUATE = "GR", _("Graduate")

    name = models.CharField(
        max_length=2, choices=Types.choices, default=Types.FULL_TIME
    )


class Job(models.Model):
    SALARY_FORMAT_CHOICES = [
        (
            "N",
            "None",
        ),  # TODO: Add validator to check salary value is 0 if salary format is none
        ("H", "Hourly"),
        ("W", "Weekly"),
        ("M", "Monthly"),
        ("Y", "Yearly"),
    ]

    title = models.CharField(max_length=50, validators=[MinLengthValidator(4)])
    company = models.CharField(max_length=50, blank=False)
    description = models.TextField(max_length=1000)

    job_types = models.ManyToManyField(JobTypes)
    sector = models.CharField(max_length=64)

    remote_options = models.ManyToManyField(RemoteOptions)
    location = models.CharField(max_length=50, blank=False)
    postcode = models.CharField(max_length=8, blank=True)

    salary_format = models.CharField(max_length=1, choices=SALARY_FORMAT_CHOICES)
    salary = models.PositiveIntegerField()

    start_time = models.TimeField(blank=True, null=True)
    end_time = models.TimeField(blank=True, null=True)
    days_of_week = models.ManyToManyField(DaysOfWeek)

    application_is_open = models.BooleanField(default=True)
    created_by = models.ForeignKey(User, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)


class Application(models.Model):
    STATUS_CHOICES = [
        ("P", "Pending"),
        ("A", "Accepted"),
        ("R", "Rejected"),
    ]

    job = models.ForeignKey(Job, on_delete=models.CASCADE, related_name="applications")
    applicant = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name="applications"
    )
    resume = models.FileField(upload_to="resumes/", blank=True, null=True)
    cover_letter = models.TextField(max_length=500, blank=True, null=True)
    status = models.CharField(max_length=1, choices=STATUS_CHOICES, default="P")
    applied_at = models.DateTimeField(auto_now_add=True)
