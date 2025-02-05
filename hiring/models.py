from django.db import models
from django.contrib.auth.models import User

class Jobseeker(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    name = models.CharField(max_length=100)

class Employer(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    name = models.CharField(max_length=100)

class Notification(models.Model):
    recipient = models.ForeignKey(User, on_delete=models.CASCADE, null=False, blank=False)
    type = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    is_read = models.BooleanField(default=False)
