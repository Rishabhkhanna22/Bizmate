from django.db import models
from django.contrib.auth.models import User
from hiring.models import Jobseeker

class Leaderboard(models.Model):
    jobseeker = models.OneToOneField(Jobseeker, on_delete=models.CASCADE)
    points = models.IntegerField(default=0)
    profile_complete = models.BooleanField(default=False)
    profile_completion_percentage = models.IntegerField(default=0)

    def update_profile_completion(self):
        """Update profile completion status and percentage."""
        is_complete = self.jobseeker.is_profile_complete()
        self.profile_complete = is_complete
        if is_complete:
            self.profile_completion_percentage = 100
        else:
            # Calculate profile completion percentage based on filled fields
            fields_filled = sum(1 for field in [
                self.jobseeker.sector,
                self.jobseeker.availability,
                self.jobseeker.location,
                self.jobseeker.education,
                self.jobseeker.experience,
                self.jobseeker.skills,
                self.jobseeker.cv_file
            ] if field)
            total_fields = len([self.jobseeker.sector, self.jobseeker.availabilities,
                                self.jobseeker.location, self.jobseeker.education,
                                self.jobseeker.experience, self.jobseeker.skills, self.jobseeker.cv_file])
            self.profile_completion_percentage = (fields_filled / total_fields) * 100
        self.save()

    def __str__(self):
        return f"{self.jobseeker.user.username} - {self.points} points"
