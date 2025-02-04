from django.db import models
from django.contrib.auth.models import User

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

class JobSeeker(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    education = models.TextField()
    work_experience = models.TextField()
    skills = models.TextField()
    resume = models.FileField(upload_to='resumes/', null=True, blank=True)

    def __str__(self):
        return self.user.username

    @property
    def favourite_jobs(self):
        return JobPosting.objects.filter(favourite__job_seeker=self)

    @property
    def applied_jobs(self):
        return JobPosting.objects.filter(application__job_seeker=self)

class Favourite(models.Model):
    job_seeker = models.ForeignKey(JobSeeker, on_delete=models.CASCADE)
    job_posting = models.ForeignKey(JobPosting, on_delete=models.CASCADE)
    saved_on = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('job_seeker', 'job_posting')  # Prevent duplicate favourites

    def __str__(self):
        return f"{self.job_seeker.user.username} - {self.job_posting.title}"

class Application(models.Model):
    job_seeker = models.ForeignKey(JobSeeker, on_delete=models.CASCADE)
    job_posting = models.ForeignKey(JobPosting, on_delete=models.CASCADE)
    applied_on = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('job_seeker', 'job_posting')  # Prevent duplicate applications

    def __str__(self):
        return f"{self.job_seeker.user.username} - {self.job_posting.title}"
