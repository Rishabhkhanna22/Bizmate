from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect, get_object_or_404
from hiring.models import Notification

@login_required
def notifications(request):
    user = request.user
    read_notifications = Notification.objects.filter(recipient=user, is_read=True).order_by('created_at')
    unread_notifications = Notification.objects.filter(recipient=user, is_read=False).order_by('created_at')
    return render(request, 'notifications.html', {'read_notifications': read_notifications,'unread_notifications': unread_notifications})


@login_required
def change_notification_to_read(request, notification_id):
    if request.method == 'POST':
        notification = get_object_or_404(Notification, id=notification_id)
        notification.is_read = True
        notification.save()
    return redirect('notifications')