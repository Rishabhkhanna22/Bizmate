from django.db import models
from django.core.validators import MinLengthValidator
from django.contrib.auth.models import AbstractUser
from django.utils.translation import gettext_lazy as _


class User(AbstractUser):
    company = models.ForeignKey("Company", related_name="employees", on_delete=models.SET_NULL, null=True)


# class Jobseeker(models.Model):
#     user = models.OneToOneField(User, on_delete=models.CASCADE)
#     name = models.CharField(max_length=100)


# class Employer(models.Model):
#     user = models.OneToOneField(User, on_delete=models.CASCADE)
#     name = models.CharField(max_length=100)



class Company(models.Model):
    name = models.CharField(max_length=100, blank=False)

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

    day = models.CharField(max_length=2, choices=days_of_week_choices)

class RemoteOptions(models.Model):
    remote_choices = {
        'R': 'Remote',
        'H': 'Hybrid',
        'O': 'On-Site'
    }

    choice = models.CharField(max_length=1, choices=remote_choices)

class Job(models.Model):
    salary_format_choices = {
        'N': 'None',    #TODO: Add validator to check salary value is 0 if salary format is none
        'H': 'Hourly',
        'W': 'Weekly',
        'M': 'Monthly',
        'Y': 'Yearly'
    }

    class JobType(models.TextChoices):
        FULL_TIME = "full_time", _("Full-Time")
        PART_TIME = "part_time", _("Part-Time")
        INTERNSHIP = "internship", _("Internship")
        PLACEMENT = "placement", _("Placement")
        GRADUATE = "graduate", _("Graduate")

    title = models.CharField(max_length=50, validators=[MinLengthValidator(4)])
    company = models.ForeignKey(Company, on_delete=models.CASCADE)
    description = models.TextField(max_length=1000)
    
    job_type = models.CharField(max_length=10, choices=JobType, default=JobType.FULL_TIME)
    sector = models.CharField(max_length=64)    #May work better as a choice field. Can also be optional

    remote_options = models.ManyToManyField(RemoteOptions) #May work better as a single choice field
    location = models.CharField(max_length=50, blank=False)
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

    def salary_display(self):
        return f"£{self.salary:,}"
