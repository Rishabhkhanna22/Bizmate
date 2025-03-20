from django.db.models.signals import post_save
from django.dispatch import receiver
from django.contrib.auth.models import User
from hiring.models import Jobseeker, Employer, Application, Leaderboard

@receiver(post_save, sender=Jobseeker)
def update_points_on_profile_completion(sender, instance, **kwargs):
    if instance.is_profile_complete() and not instance.profile_completed:
        leaderboard, _ = Leaderboard.objects.get_or_create(jobseeker=instance)
        leaderboard.points += 50    # 50 points awarded when profile is fully filled
        leaderboard.assign_badges()
        leaderboard.save()
        instance.profile_completed = True
        instance.save()

@receiver(post_save, sender=Application)
def update_points_on_application(sender, instance, created, **kwargs):
    if created:
        leaderboard, _ = Leaderboard.objects.get_or_create(jobseeker=instance.jobseeker)
        leaderboard.points += 10  #  10 points per job application
        leaderboard.assign_badges()
        leaderboard.save()
