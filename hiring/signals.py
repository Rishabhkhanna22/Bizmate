from django.db.models.signals import post_save
from django.dispatch import receiver
from hiring.models import Application, Jobseeker

@receiver(post_save, sender=Jobseeker)
def update_jobseeker_profile_status(sender, instance, **kwargs):
    if instance.is_profile_complete():
        instance.total_points += 50
        instance.save()

@receiver(post_save, sender=Application)
def update_points_on_application(sender, instance, created, **kwargs):
    """Update points when a job application is created."""
    if created:
        instance.jobseeker.total_points += 10  # 10 points for each application
        instance.jobseeker.save()
