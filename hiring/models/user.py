from django.db import models
from django.contrib.auth.models import User


class BaseUser(models.Model):
    """Abstract base model for users."""

    user = models.OneToOneField(User, on_delete=models.CASCADE)
    profile_picture = models.ImageField(upload_to='profile_pics/', null=True, blank=True)

    class Meta:
        abstract = True


class Jobseeker(BaseUser):
    """Jobseeker model inheriting from BaseUser."""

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

    def get_skills_list(self):
        return [skill.strip() for skill in self.skills.split(",")] if self.skills else None

    def get_experience_list(self):
        return [experience.strip() for experience in self.experience.split(",")] if self.experience else None


class Employer(BaseUser):
    """Employer model inheriting from BaseUser."""

    company_name = models.CharField(max_length=50)
    about = models.TextField(max_length=500)
    saved_jobseekers = models.ManyToManyField(Jobseeker, related_name="saved_by_employers")

    class Meta:
        verbose_name = 'Employer'
        verbose_name_plural = 'Employers'

    def __str__(self):
        return f"Employer: {self.company_name}"
