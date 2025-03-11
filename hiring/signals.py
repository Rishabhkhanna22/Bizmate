from django.db.models.signals import post_save
from django.dispatch import receiver

@receiver(post_save, sender=User)
def create_baseuser(sender, instance, created, **kwargs):
    if created:
        BaseUser.objects.create(user=instance)
