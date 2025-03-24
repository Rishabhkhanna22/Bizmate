from django.db import models
from django.contrib.auth.models import User
from django.contrib.contenttypes.fields import GenericForeignKey
from django.contrib.contenttypes.models import ContentType

class Notification(models.Model):
    INVITE = 'invite'
    MESSAGE = 'message'
    STATUS_UPDATE = 'status_update'

    NOTIFICATION_TYPES = [
        (INVITE, 'Invite'),
        (MESSAGE, 'Message'),
        (STATUS_UPDATE, 'Status Update'),
    ]

    recipient = models.ForeignKey(User, on_delete=models.CASCADE)
    type = models.CharField(max_length=20, choices=NOTIFICATION_TYPES)

    content_type = models.ForeignKey(ContentType, on_delete=models.CASCADE)
    object_id = models.PositiveIntegerField()
    context = GenericForeignKey('content_type', 'object_id')

    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        if self.type == self.MESSAGE and isinstance(self.context, Message):
            return f"You have received a message from {self.context.sender.username}"

        elif self.type == self.INVITE and isinstance(self.context, JobPosting):
            return f"You have received an invite from {self.context.company.name} to apply for {self.context.title}"

        elif self.type == self.STATUS_UPDATE and isinstance(self.context, Application):
            return f"There is a status update for your application to {self.context.job_posting.title}"

        return f"{self.recipient.username} - {self.get_type_display()}"
