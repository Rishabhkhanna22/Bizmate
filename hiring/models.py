from django.db import models
from django.contrib.auth.models import User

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
    availability = models.CharField(
        max_length=10, choices=AVAILABILITY_CHOICES, blank=True, null=True
    )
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
    title = models.CharField(max_length=200)
    description = models.TextField()
    company_name = models.CharField(max_length=100)
    location = models.CharField(max_length=100)
    minimum_criteria = models.TextField()
    desirable_criteria = models.TextField()
    posted_by = models.ForeignKey(User, on_delete=models.CASCADE)
    posted_on = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title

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
    # job = models.ForeignKey(Job, on_delete=models.CASCADE)
    status = models.CharField(max_length=2, choices=Status.choices, default=Status.APPLIED)
    applied_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    job_posting = models.ForeignKey(JobPosting, on_delete=models.CASCADE)
    applied_on = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('jobseeker', 'job_posting')  # Prevent duplicate applications
    
    def __str__(self):
        return f"{self.job_seeker.user.username} - {self.job_posting.title}"
