from django.db import models
from hiring.models.user import Jobseeker

class Leaderboard(models.Model):
    jobseeker = models.OneToOneField(Jobseeker, on_delete=models.CASCADE)
    points = models.IntegerField(default=0)
    badges = models.CharField(max_length=255, blank=True)  # Store badge emojis or names

    def assign_badges(self):
        badges = []
        if self.points >= 100:
            badges.append("Champion")
        if self.points >= 50:
            badges.append("Profile Complete")
        if self.points >= 10:
            badges.append("First Steps")
        self.badges = " ".join(badges)
        self.save()

    def __str__(self):
        return f"{self.jobseeker.user.username} - {self.points} points"
