from django.db import models
from hiring.models.user import Jobseeker

class Leaderboard(models.Model):
    jobseeker = models.OneToOneField(Jobseeker, on_delete=models.CASCADE)
    points = models.IntegerField(default=0)
    badges = models.CharField(max_length=255, blank=True)  # Store badge names

    def assign_badges(self):
        badges = []
        if self.points >= 200:
            self.badges="Master"
        elif self.points >= 100:
            self.badges = "Champion"
        elif self.points >= 50:
            self.badges= "Profile Complete"
        elif self.points >= 10:
            self.badges = "First Steps"
        self.save()

    def __str__(self):
        return f"{self.jobseeker.user.username} - {self.points} points"
