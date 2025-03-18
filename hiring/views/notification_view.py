from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.views.generic.list import ListView
from django.shortcuts import render, redirect, get_object_or_404

from hiring.models import Notification


class NotificationListView(LoginRequiredMixin, ListView):
    model = Notification
    paginate_by = 25
    ordering = ["is_read", "-created_at"]

    def get_queryset(self):
        return super().get_queryset().filter(recipient=self.request.user)


@login_required
def change_notification_to_read(request, notification_id):
    if request.method == 'POST':
        notification = get_object_or_404(Notification, id=notification_id)
        notification.is_read = True
        notification.save()
    return redirect('notifications')