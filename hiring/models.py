from django.db import models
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


class Job(models.Model):
    title = models.CharField(max_length=50, blank=False)
    company = models.ForeignKey(Company, on_delete=models.CASCADE)
    created_by = models.ForeignKey(User, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    description = models.TextField(max_length=1000)
    location = models.CharField(max_length=50, blank=False)
    salary = models.PositiveIntegerField()

    class JobType(models.TextChoices):
        FULL_TIME = "full_time", _("Full-Time")
        PART_TIME = "part_time", _("Part-Time")
        INTERNSHIP = "internship", _("Internship")
        PLACEMENT = "placement", _("Placement")
        GRADUATE = "graduate", _("Graduate")
    job_type = models.CharField(max_length=10, choices=JobType, default=JobType.FULL_TIME)

    def salary_display(self):
        return f"£{self.salary:,}"
