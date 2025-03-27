from django.db import models
from django.contrib.auth.models import User
from django.contrib.contenttypes.fields import GenericForeignKey
from django.contrib.contenttypes.models import ContentType

class Notification(models.Model):
    """Model for notifications"""

    # Notification types
    INVITE = 'invite'
    MESSAGE = 'message'
    STATUS_UPDATE = 'status_update'

    # Notification type choices
    NOTIFICATION_TYPES = [
        (INVITE, 'Invite'),
        (MESSAGE, 'Message'),
        (STATUS_UPDATE, 'Status Update'),
    ]

    # Notification fields
    recipient = models.ForeignKey(User, on_delete=models.CASCADE)
    type = models.CharField(max_length=20, choices=NOTIFICATION_TYPES)

    job_posting = models.ForeignKey("JobPosting", on_delete=models.CASCADE, null=True, blank=True)
    application = models.ForeignKey("Application", on_delete=models.CASCADE, null=True, blank=True)
    message = models.ForeignKey("Message", on_delete=models.CASCADE, null=True, blank=True)

    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        if self.type == self.MESSAGE:
            return f"You have received a message from {self.message.sender.username}"

        elif self.type == self.INVITE:
            return f"You have received an invite from {self.job_posting.company} to apply for {self.job_posting.title}"

        elif self.type == self.STATUS_UPDATE:
            return f"There is a status update on your application for {self.application.job_posting.title} at {self.application.job_posting.company}"

        return f"Notification type is not recognised"
