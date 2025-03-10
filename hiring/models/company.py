from django.db import models
from django.core.validators import MaxValueValidator


class Company(models.Model):
    name = models.CharField(max_length=100)
    description = models.TextField(max_length=10000)

    def __str__(self):
        return self.name

class Rating(models.Model):
    jobseeker = models.ForeignKey("Jobseeker", on_delete=models.CASCADE, related_name="jobseeker_ratings", editable=False)
    company = models.ForeignKey("Company", on_delete=models.CASCADE, related_name="employer_ratings", editable=False)
    value = models.PositiveSmallIntegerField(validators=[MaxValueValidator(5)])
    created_at = models.DateTimeField(auto_now_add=True, editable=False)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]

