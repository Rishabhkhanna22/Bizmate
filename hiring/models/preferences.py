from django.db import models


class Sector(models.Model):
    class SectorChoices(models.TextChoices):
        EDUCATION = "ED", "Education"
        ENGINEERING = "EN", "Engineering"
        FINANCE = "FI", "Finance"
        GOVERNMENT = "GO", "Government"
        HEALTHCARE = "HE", "Healthcare"
        HOSPITALITY = "HO", "Hospitality & Leisure"
        HUMAN_RESOURCES = "HR", "Human Resources"
        LEGAL = "LE", "Legal & Compliance"
        MANUFACTURING = "MA", "Manufacturing"
        RETAIL = "RE", "Retail Trade"
        TECHNOLOGY = "TE", "Technology"
        TRANSPORTATION = "TR", "Transportation & Logistics"
        OTHER = "OT", "Other"

    name = models.CharField(max_length=2, choices=SectorChoices, default="OT", unique=True)

    def __str__(self):
        return self.SectorChoices(self.name).label


class Availability(models.Model):
    class AvailabilityChoices(models.TextChoices):
        FULL_TIME = "FT", "Full-Time"
        PART_TIME = "PT", "Part-Time"
        FREELANCE = "FL", "Freelance"
        INTERNSHIP = "IN", "Internship"
        PLACEMENT = "PL", "Placement"
        GRADUATE = "GR", "Graduate"

    name = models.CharField(max_length=2, choices=AvailabilityChoices, default="FT", unique=True)

    def __str__(self):
        return self.AvailabilityChoices(self.name).label


class Location(models.Model):
    class LocationChoices(models.IntegerChoices):
        REMOTE = 1, "Remote"
        BIRMINGHAM = 2, "Birmingham"
        BRISTOL = 3, "Bristol"
        CAMBRIDGE = 4, "Cambridge"
        EDINBURGH = 5, "Edinburgh"
        GLASGOW = 6, "Glasgow"
        LEEDS = 7, "Leeds"
        LEICESTER = 8, "Leicester"
        LIVERPOOL = 9, "Liverpool"
        LONDON = 10, "London"
        MANCHESTER = 11, "Manchester"
        NEWCASTLE = 12, "Newcastle"
        NOTTINGHAM = 13, "Nottingham"
        OXFORD = 14, "Oxford"
        SHEFFIELD = 15, "Sheffield"

    name = models.PositiveSmallIntegerField(choices=LocationChoices, default=1, unique=True)

    def __str__(self):
        return self.LocationChoices(self.name).label


class Education(models.Model):
    class EducationChoices(models.IntegerChoices):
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
