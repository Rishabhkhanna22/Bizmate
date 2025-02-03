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
    education = models.TextField(blank=True)
    experience = models.TextField(blank=True)
    skills = models.TextField(blank=True)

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
    
# Cv editing model 
class CV(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    file = models.FileField(upload_to='cv_files/', null=True, blank=True)
    updated_at = models.DateTimeField(auto_now=True)
