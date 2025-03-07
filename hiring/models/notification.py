from django.db import models
from django.contrib.auth.models import User
from hiring.models.job import JobPosting

class Notification(models.Model):
    recipient = models.ForeignKey(User, on_delete=models.CASCADE)
    type = models.TextField()
    job = models.ForeignKey(JobPosting, null=True, blank=True, on_delete=models.CASCADE)  # New field for invite notifications
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.recipient.username} - {self.type}"
