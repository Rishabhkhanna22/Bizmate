from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinLengthValidator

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

    day = models.CharField(max_length=2, choices=days_of_week_choices)

class RemoteOptions(models.Model):
    remote_choices = {
        'R': 'Remote',
        'H': 'Hybrid',
        'O': 'On-Site'
    }

    choice = models.CharField(max_length=1, choices=remote_choices)
    

class JobListing(models.Model):
    work_type_choices = {
        'I': 'Internship',
        'P': 'Part-time',
        'F': 'Full-time'
    }
    
    salary_format_choices = {
        'N': 'None',    #TODO: Add validator to check salary value is 0 if salary format is none
        'H': 'Hourly',
        'W': 'Weekly',
        'M': 'Monthly',
        'Y': 'Yearly'
    }

    employer = models.ForeignKey(Employer, on_delete=models.CASCADE)
    job_title = models.CharField(max_length=64, validators=[MinLengthValidator(4)])
    description = models.TextField()    #Can be changed to charfield with specific character limit
    
    work_type = models.CharField(max_length=1, choices=work_type_choices)
    sector = models.CharField(max_length=64)    #May work better as a choice field. Can also be optional
    #min_experience e.g. graduate, one year, two, five...  or  entry level, junior, senior...
    
    remote_options = models.ManyToManyField(RemoteOptions) #May work better as a single choice field
    postcode = models.CharField(max_length=8, blank=True) #TODO: Not required if and only if remote option available. Helps in knowing distance from applicant to location.
    #address ?
    
    salary_format = models.CharField(max_length=1, choices=salary_format_choices)   #whether salary is hourly, weekly etc.
    salary = models.PositiveIntegerField()  #Min value 0
    
    start_time = models.TimeField(blank=True, null=True)   #Does not need to be specified
    end_time = models.TimeField(blank=True, null=True)     #Does not need to be specified
    days_of_week = models.ManyToManyField(DaysOfWeek)       #Optional, Can be many days of the week
    
    application_is_open = models.BooleanField(default=True) #True if application is still active, false if it has been filled/deleted
    date_created = models.DateTimeField(auto_now_add=True)      #Date Created and Date Modified may not be necessary or may work better with time included.
    date_last_modified = models.DateTimeField(auto_now=True)

    

