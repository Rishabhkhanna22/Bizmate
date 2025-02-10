from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinLengthValidator


# Abstract base model for users
class BaseUser(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    profile_picture = models.ImageField(upload_to='profile_pics/', null=True, blank=True)

    class Meta:
        abstract = True

# Jobseeker model inheriting from BaseUser
class Jobseeker(BaseUser):
    first_name = models.CharField(max_length=50)
    last_name = models.CharField(max_length=50)
    location = models.CharField(max_length=100, blank=True, null=True)
    skills = models.TextField(blank=True, null=True)
    AVAILABILITY_CHOICES = [
        ("full-time", "Full-time"),
        ("part-time", "Part-time"),
        ("freelance", "Freelance"),
    ]
    availability = models.CharField(max_length=10, choices=AVAILABILITY_CHOICES, blank=True, null=True)
    education = models.TextField(blank=True)
    experience = models.TextField(blank=True)
    skills = models.TextField(blank=True)
    cv_file = models.FileField(upload_to='cv_files/', null=True, blank=True)
    
    class Meta:
        verbose_name = 'Jobseeker'
        verbose_name_plural = 'Jobseekers'

    def __str__(self):
        return f"Jobseeker: {self._get_fullname}"
    
    @property
    def _get_fullname(self):
        return f"{self.user.first_name} {self.user.last_name}"
      
    @property
    def favourite_jobs(self):
        return JobPosting.objects.filter(favourite__job_seeker=self)

    @property
    def applied_jobs(self):
        return JobPosting.objects.filter(application__job_seeker=self)

# Employer model inheriting from BaseUser
class Employer(BaseUser):
    company_name = models.CharField(max_length=50)
    about = models.TextField(max_length=500)
    saved_jobseekers = models.ManyToManyField(
        Jobseeker, related_name="saved_by_employers"
    )

    class Meta:
        verbose_name = 'Employer'
        verbose_name_plural = 'Employers'

    def __str__(self):
        return f"Employer: {self.company_name}"
      
class Notification(models.Model):
    recipient = models.ForeignKey(User, on_delete=models.CASCADE, null=False, blank=False)
    type = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    is_read = models.BooleanField(default=False)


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
    job_seeker = models.ForeignKey(Jobseeker, on_delete=models.CASCADE)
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

    jobseeker = models.ForeignKey(Jobseeker, on_delete=models.CASCADE)
    job_posting = models.ForeignKey(JobPosting, on_delete=models.CASCADE)
    status = models.CharField(max_length=2, choices=Status.choices, default=Status.APPLIED)
    applied_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    applied_on = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('jobseeker', 'job_posting')  # Prevent duplicate applications

    def __str__(self):
        return f"{self.job_seeker.user.username} - {self.job_posting.title}"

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

    day = models.CharField(max_length=2, choices=DAYS_OF_WEEK_CHOICES, default='MO', unique=True)

    def __str__(self):
        return f'{self.days_of_week_choices[self.day]}'

class RemoteOptions(models.Model):
    REMOTE_CHOICES = [
        ("R", "Remote"),
        ("H", "Hybrid"),
        ("O", "On-Site"),
    ]

    choice = models.CharField(max_length=1, choices=REMOTE_CHOICES, default='R', unique=True)

    def __str__(self):
        return f'{self.remote_choices[self.choice]}'

class JobType(models.Model):
    class Types(models.TextChoices):
        FULL_TIME = "FT", "Full-Time"
        PART_TIME = "PT", "Part-Time"
        INTERNSHIP = "IN", "Internship"
        PLACEMENT = "PM", "Placement"
        GRADUATE = "GR", "Graduate"

    name = models.CharField(max_length=2, choices=Types, default='FT', unique=True)

    def __str__(self):
        return f'{self.Types(self.name).label}'

class JobListing(models.Model):
    salary_format_choices = {
        'N': 'None',    #TODO: Add validator to check salary value is 0 if salary format is none
        'H': 'Hourly',
        'W': 'Weekly',
        'M': 'Monthly',
        'Y': 'Yearly'
    }

    title = models.CharField(max_length=50, validators=[MinLengthValidator(4)])
    company = models.CharField(max_length=50, blank=False)
    description = models.TextField(max_length=1000)

    job_types = models.ManyToManyField(JobType, blank=True) #May work better as a single choice field
    sector = models.CharField(max_length=64)    #May work better as a choice field. Can also be optional

    remote_options = models.ManyToManyField(RemoteOptions, blank=True) #May work better as a single choice field
    location = models.CharField(max_length=50, blank=False) #May work as a many to many field or choice field too
    postcode = models.CharField(max_length=8, blank=True) #TODO: Not required if and only if remote option available. Helps in knowing distance from applicant to location.
    
    salary_format = models.CharField(max_length=1, choices=salary_format_choices) 
    salary = models.PositiveIntegerField()
    
    start_time = models.TimeField(blank=True, null=True)   #Does not need to be specified
    end_time = models.TimeField(blank=True, null=True)     #Does not need to be specified
    days_of_week = models.ManyToManyField(DaysOfWeek, blank=True)       #Optional, Can be many days of the week
    
    application_is_open = models.BooleanField(default=True) #True if application is still active, false if it has been filled/deleted
    created_by = models.ForeignKey(User, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

"""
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
"""
