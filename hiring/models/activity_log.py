from django.db import models
from django.contrib.auth.models import User
from django.utils.timezone import now

class AdminActivityLog(models.Model):
    """Model to log admin activities"""

    # Choices for action types
    ACTION_TYPES = [
        ('DELETE', 'Delete'),
        ('EDIT', 'Edit'),
        ('DEACTIVATE', 'Deactivate'),
        ('ACTIVATE', 'Activate'),
    ]

    admin_user = models.ForeignKey(User, on_delete=models.CASCADE)
    action_type = models.CharField(max_length=10, choices=ACTION_TYPES)
    object_repr = models.CharField(max_length=255)
    timestamp = models.DateTimeField(default=now)

    def __str__(self):
        return f"{self.admin_user.username} {self.action_type} {self.object_repr} at {self.timestamp}"