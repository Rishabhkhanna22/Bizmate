from django.views.generic.base import View
from django.views.generic.list import ListView
from django.shortcuts import reverse, redirect, get_object_or_404

from hiring.models import Notification
from hiring.helpers import UserIsAuthenticatedMixin

"""View to list a user's notifications"""
class NotificationListView(UserIsAuthenticatedMixin, ListView):
    model = Notification
    paginate_by = 25
    ordering = ["is_read", "-created_at"]

    def get_queryset(self):
        return super().get_queryset().filter(recipient=self.request.user)

"""View to show if a notification has been read"""
class ReadNotificationView(UserIsAuthenticatedMixin, View):
    def post(self, request, notification_id):
        notification = get_object_or_404(Notification, id=notification_id)
        notification.is_read = True
        notification.save()
        return redirect(reverse("notifications"))
