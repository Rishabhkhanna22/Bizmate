from django.db import models
from django.contrib.auth.models import User

class BaseUser(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    name = models.CharField(max_length=100)

    class Meta:
        abstract = True

class Jobseeker(BaseUser):
    pass

class Employer(BaseUser):
    pass
