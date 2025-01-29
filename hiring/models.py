from django.db import models
from django.contrib.auth.models import AbstractUser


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


class JobListing(models.Model):
    company = models.ForeignKey(Company, on_delete=models.CASCADE)
    listed_by = models.ForeignKey(User, on_delete=models.CASCADE)
    listed_on = models.DateTimeField(auto_now_add=True)
    description = models.TextField(max_length=1000)
    city = models.CharField(max_length=50, blank=False)
    country = models.CharField(max_length=50, blank=False)

    def get_location(self):
        return f"{self.city}, {self.country}"
