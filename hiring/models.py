from django.db import models
from django.contrib.auth.models import User

# Abstract base model for users
class BaseUser(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)


class Notification(models.Model):
    recipient = models.ForeignKey(User, on_delete=models.CASCADE, null=False, blank=False)
    type = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    is_read = models.BooleanField(default=False)

# Jobseeker model inheriting from BaseUser
class Jobseeker(BaseUser):
    first_name = models.CharField(max_length=50)
    last_name = models.CharField(max_length=50)
    location = models.CharField(max_length=100, blank=True, null=True)
    skills = models.TextField(blank=True, null=True)

    EXPERIENCE_LEVEL_CHOICES = [
        ("junior", "Junior"),
        ("mid", "Mid-level"),
        ("senior", "Senior"),
    ]
    experience_level = models.CharField(
        max_length=10, choices=EXPERIENCE_LEVEL_CHOICES, blank=True, null=True
    )

    AVAILABILITY_CHOICES = [
        ("full-time", "Full-time"),
        ("part-time", "Part-time"),
        ("freelance", "Freelance"),
    ]
    availability = models.CharField(
        max_length=10, choices=AVAILABILITY_CHOICES, blank=True, null=True
    )

    class Meta:
        verbose_name = 'Jobseeker'
        verbose_name_plural = 'Jobseekers'

    def __str__(self):
        return f"Jobseeker: {self.get_fullname}"

    @property
    def get_fullname(self):
        return f"{self.first_name} {self.last_name}"

# Employer model inheriting from BaseUser
class Employer(BaseUser):
    company_name = models.CharField(max_length=50)
    about = models.TextField(max_length=500)

    class Meta:
        verbose_name = 'Employer'
        verbose_name_plural = 'Employers'

    def __str__(self):
        return f"Employer: {self.company_name}"
