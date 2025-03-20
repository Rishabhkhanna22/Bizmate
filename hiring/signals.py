from django.db.models.signals import post_save
from django.dispatch import receiver
from hiring.models import JobApplication, Leaderboard

@receiver(post_save, sender=User)
def create_baseuser(sender, instance, created, **kwargs):
    if created:
        BaseUser.objects.create(user=instance)

@receiver(post_save, sender=Jobseeker)
def update_points_on_profile_completion(sender, instance, **kwargs):
    if instance.is_profile_complete():
        leaderboard, _ = Leaderboard.objects.get_or_create(jobseeker=instance)
        leaderboard.points += 50    # 50 points awarded when profile is fully filled
        leaderboard.assign_badges()
        leaderboard.save()

@receiver(post_save, sender=JobApplication)
def update_points_on_application(sender, instance, created, **kwargs):
    if created:
        leaderboard, _ = Leaderboard.objects.get_or_create(jobseeker=instance.jobseeker)
        leaderboard.points += 10  #  10 points per job application
        leaderboard.assign_badges()
        leaderboard.save()
