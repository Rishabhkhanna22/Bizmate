from django.db import models
from django.contrib.auth.models import User

class Jobseeker(models.Model):
    name = models.Charfield(max_length=100)

class Employer(models.Model):
    name = models.Charfield(max_length=100)