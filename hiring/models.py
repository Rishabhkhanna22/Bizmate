from django.db import models
from django.contrib.auth.models import User

# Abstract base model for users
class BaseUser(models.Model):
    # One-to-one relationship with the built-in User model
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    # Email field
    email = models.EmailField(max_length=100, unique=True)

    class Meta:
        abstract = True
        verbose_name = 'User'
        verbose_name_plural = 'Users'

    def __str__(self):
        return self.name

# Jobseeker model inheriting from BaseUser
class Jobseeker(BaseUser):
    # First and last name fields
    first_name = models.CharField(max_length=20)
    last_name = models.CharField(max_length=20)

    class Meta:
        verbose_name = 'Jobseeker'
        verbose_name_plural = 'Jobseekers'

    def __str__(self):
        return f"Jobseeker: {self.get_fullname()}"
    
    def get_fullname(self):
        return f"{self.first_name} {self.last_name}"

# Employer model inheriting from BaseUser
class Employer(BaseUser):
    # Company name field
    company_name = models.CharField(max_length=50)
    # Company description field
    about = models.TextField(max_length=500)

    class Meta:
        verbose_name = 'Employer'
        verbose_name_plural = 'Employers'

    def __str__(self):
        return f"Employer: {self.name}"