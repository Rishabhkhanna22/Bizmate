from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinLengthValidator
from django.utils.translation import gettext_lazy as _


class Jobseeker(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    name = models.CharField(max_length=100)


class Employer(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    name = models.CharField(max_length=100)



class DaysOfWeek(models.Model):
    days_of_week_choices = {
        'MO': 'Monday',
        'TU': 'Tuesday',
        'WE': 'Wednesday',
        'TH': 'Thursday',
        'FR': 'Friday',
        'SA': 'Saturday',
        'SU': 'Sunday'
    }

    day = models.CharField(max_length=2, choices=days_of_week_choices, default='MO')

class RemoteOptions(models.Model):
    remote_choices = {
        'R': 'Remote',
        'H': 'Hybrid',
        'O': 'On-Site'
    }

    choice = models.CharField(max_length=1, choices=remote_choices, default='R')

class JobTypes(models.Model):
    class Types(models.TextChoices):
        FULL_TIME = "FT", _("Full-Time")
        PART_TIME = "PT", _("Part-Time")
        INTERNSHIP = "IN", _("Internship")
        PLACEMENT = "PM", _("Placement")
        GRADUATE = "GR", _("Graduate")

    name = models.CharField(max_length=2, choices=Types, default='FT')

class Job(models.Model):
    salary_format_choices = {
        'N': 'None',    #TODO: Add validator to check salary value is 0 if salary format is none
        'H': 'Hourly',
        'W': 'Weekly',
        'M': 'Monthly',
        'Y': 'Yearly'
    }

    title = models.CharField(max_length=50, validators=[MinLengthValidator(4)])
    company = models.CharField(max_length=50, blank=False) #Use CharField for now until other models are done
    description = models.TextField(max_length=1000)

    job_types = models.ManyToManyField(JobTypes) #May work better as a single choice field
    sector = models.CharField(max_length=64)    #May work better as a choice field. Can also be optional

    remote_options = models.ManyToManyField(RemoteOptions) #May work better as a single choice field
    location = models.CharField(max_length=50, blank=False) #May work as a many to many field or choice field too
    postcode = models.CharField(max_length=8, blank=True) #TODO: Not required if and only if remote option available. Helps in knowing distance from applicant to location.
    
    salary_format = models.CharField(max_length=1, choices=salary_format_choices) 
    salary = models.PositiveIntegerField()
    
    start_time = models.TimeField(blank=True, null=True)   #Does not need to be specified
    end_time = models.TimeField(blank=True, null=True)     #Does not need to be specified
    days_of_week = models.ManyToManyField(DaysOfWeek)       #Optional, Can be many days of the week
    
    application_is_open = models.BooleanField(default=True) #True if application is still active, false if it has been filled/deleted
    created_by = models.ForeignKey(User, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)


class Application(models.Model):
    job = models.ForeignKey(Job, on_delete=models.CASCADE, related_name='applications')
    applicant = models.ForeignKey(User, on_delete=models.CASCADE, related_name='applications')
    resume = models.FileField(upload_to='resumes/', blank=True, null=True)
    cover_letter = models.TextField(max_length=500, blank=True, null=True)
    status_choices = [
        ('P', 'Pending'),
        ('A', 'Accepted'),
        ('R', 'Rejected')
    ]
    status = models.CharField(max_length=1, choices=status_choices, default='P')
    applied_at = models.DateTimeField(auto_now_add=True)

class SavedJobseeker(models.Model):
    employer = models.ForeignKey(User, on_delete=models.CASCADE, related_name="saved_jobseekers")
    jobseeker = models.ForeignKey(Jobseeker, on_delete=models.CASCADE, related_name="saved_by")
    saved_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("employer", "jobseeker")  # Prevent duplicate saves
