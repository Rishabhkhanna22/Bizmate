from hiring.models import Notification

def create_application_status_change_notification(application):
    Notification.objects.create(
        type=Notification.STATUS_UPDATE,
        recipient=application.jobseeker.user,
        application=application
    )
