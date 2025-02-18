from django.db import models


class DaysOfWeek(models.Model):
    DAYS_OF_WEEK_CHOICES = [
        ("MO", "Monday"),
        ("TU", "Tuesday"),
        ("WE", "Wednesday"),
        ("TH", "Thursday"),
        ("FR", "Friday"),
        ("SA", "Saturday"),
        ("SU", "Sunday"),
    ]

    day = models.CharField(max_length=2, choices=DAYS_OF_WEEK_CHOICES, default='MO', unique=True)

    def __str__(self):
        tmp = [choice[0] for choice in self.DAYS_OF_WEEK_CHOICES]
        return self.DAYS_OF_WEEK_CHOICES[tmp.index(self.day)][1]


class RemoteOptions(models.Model):
    REMOTE_CHOICES = [
        ("R", "Remote"),
        ("H", "Hybrid"),
        ("O", "On-Site"),
    ]

    choice = models.CharField(max_length=1, choices=REMOTE_CHOICES, default='R', unique=True)

    def __str__(self):
        tmp = [choice[0] for choice in self.REMOTE_CHOICES]
        return self.REMOTE_CHOICES[tmp.index(self.choice)][1]


class JobType(models.Model):
    class Types(models.TextChoices):
        FULL_TIME = "FT", "Full-Time"
        PART_TIME = "PT", "Part-Time"
        INTERNSHIP = "IN", "Internship"
        PLACEMENT = "PM", "Placement"
        GRADUATE = "GR", "Graduate"

    name = models.CharField(max_length=2, choices=Types, default='FT', unique=True)

    def __str__(self):
        return f'{self.Types(self.name).label}'
