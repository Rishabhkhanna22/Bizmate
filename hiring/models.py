from django.db import models
from django.contrib.auth.models import User

# Abstract base model for users
class BaseUser(models.Model):
    # One-to-one relationship with the built-in User model
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    # Name field with a maximum length of 100 characters
    name = models.CharField(max_length=100)

    class Meta:
        # Indicate that this is an abstract base class
        abstract = True

# Jobseeker model inheriting from BaseUser
class Jobseeker(BaseUser):
    pass

# Employer model inheriting from BaseUser
class Employer(BaseUser):
    pass
