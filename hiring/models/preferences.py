from django.db import models

class Sector(models.Model):
    """Sector model for job preferences"""
    class SectorChoices(models.TextChoices):
        """Choices for sector model"""
        EDUCATION = "ED", "Education"
        FINANCE = "FI", "Finance"
        GOVERNMENT = "GO", "Government"
        HEALTHCARE = "HE", "Healthcare"
        HUMAN_RESOURCES = "HR", "Human Resources"
        LEGAL = "LE", "Legal & Compliance"
        MANUFACTURING = "MA", "Manufacturing"
        RETAIL = "RE", "Retail"
        TECHNOLOGY = "TE", "Technology"
        OTHER = "OT", "Other"

    name = models.CharField(max_length=2, choices=SectorChoices, default="OT", unique=True)

    def __str__(self):
        return self.SectorChoices(self.name).label


class Availability(models.Model):
    """Availability model for job preferences"""
    class AvailabilityChoices(models.TextChoices):
        """Choices for availability model"""
        FULL_TIME = "FT", "Full-Time"
        PART_TIME = "PT", "Part-Time"
        INTERNSHIP = "IN", "Internship"
        PLACEMENT = "PL", "Placement"
        GRADUATE = "GR", "Graduate"

    name = models.CharField(max_length=2, choices=AvailabilityChoices, default="FT", unique=True)

    def __str__(self):
        return self.AvailabilityChoices(self.name).label


class Location(models.Model):
    """Location model for job preferences"""
    class LocationChoices(models.IntegerChoices):
        """Choices for location model"""
        REMOTE = 1, "Remote"
        BIRMINGHAM = 2, "Birmingham"
        BRISTOL = 3, "Bristol"
        CAMBRIDGE = 4, "Cambridge"
        EDINBURGH = 5, "Edinburgh"
        GLASGOW = 6, "Glasgow"
        LEEDS = 7, "Leeds"
        LONDON = 8, "London"
        MANCHESTER = 9, "Manchester"
        NEWCASTLE = 10, "Newcastle"
        OXFORD = 11, "Oxford"
        SHEFFIELD  = 12, "Sheffield"

    code = models.PositiveSmallIntegerField(choices=LocationChoices, default=1, unique=True)

    def __str__(self):
        return self.LocationChoices(self.code).label


class Education(models.Model):
    """Education model for job preferences"""
    class EducationChoices(models.IntegerChoices):
        """Choices for education model"""
        GCSE = 1, "GCSE"
        A_LEVEL = 2, "A-level"
        FOUNDATION = 3, "Foundation Degree"
        BACHELORS = 4, "Bachelor's Degree"
        MASTERS = 5, "Master's Degree"
        DOCTORAL = 6, "Doctoral Degree"

    # Use this to help query minimum and desired criteria in JobPosting (Numbers are ordered)
    level = models.PositiveSmallIntegerField(choices=EducationChoices, default=1, unique=True)

    def __str__(self):
        return self.EducationChoices(self.level).label
