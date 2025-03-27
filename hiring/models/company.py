from django.db import models
from django.core.validators import MaxValueValidator
from django.urls import reverse
from django.db.models import Avg

from secrets import token_urlsafe

def generate_access_token():
    return token_urlsafe()

class Company(models.Model):
    """Model representing a company."""

    name = models.CharField(max_length=100)
    description = models.TextField(max_length=10000)
    access_token = models.CharField(max_length=100, default=generate_access_token)

    def __str__(self):
        return self.name

    @property
    def get_avg_rating(self):
        """Get average rating of the company."""
        return self.company_ratings.aggregate(Avg("value", default=0))["value__avg"]

    def get_stars_display(self):
        """Get bootstrap star icon classes to display."""
        rating = self.get_avg_rating
        full_stars = int(rating)
        half_stars = 1 if rating % 1 >= 0.5 else 0
        empty_stars = 5 - (full_stars + half_stars)
        return ["bi-star-fill"] * full_stars + ["bi-star-half"] * half_stars + ["bi-star"] * empty_stars


class Rating(models.Model):
    """Model representing a rating of a jobseeker for a company."""
    jobseeker = models.ForeignKey("Jobseeker", on_delete=models.CASCADE, related_name="jobseeker_ratings", editable=False)
    company = models.ForeignKey("Company", on_delete=models.CASCADE, related_name="company_ratings", editable=False)
    value = models.PositiveSmallIntegerField(validators=[MaxValueValidator(5)])
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        unique_together = ['jobseeker', 'company']
        

    @classmethod
    def from_db(cls, db, field_names, values):
        """Override the default method to store the loaded values."""
        instance = super().from_db(db, field_names, values)
        instance._loaded_values = dict(
            zip(field_names, (value for value in values if value is not models.DEFERRED))
        )
        return instance

    def save(self, **kwargs):
        """Override the default save method to prevent updating the values of jobseeker, company and created_at."""
        if (not self._state.adding):
            if (self.jobseeker_id != self._loaded_values["jobseeker_id"]):
                raise ValueError("Updating the value of jobseeker is not allowed")
            elif (self.company_id != self._loaded_values["company_id"]):
                raise ValueError("Updating the value of company is not allowed")
            elif (self.created_at != self._loaded_values["created_at"]):
                raise ValueError("Updating the value of created_at is not allowed")
        super().save(**kwargs)

    def get_absolute_url(self):
        """Return the url to access a detail record for this rating."""
        return reverse('rating_view', args=[self.pk])
