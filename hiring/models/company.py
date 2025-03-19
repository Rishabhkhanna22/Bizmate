from django.db import models
from django.core.validators import MaxValueValidator
from django.urls import reverse
from django.db.models import Avg

from secrets import token_urlsafe

def generate_access_token():
    return token_urlsafe()

class Company(models.Model):
    name = models.CharField(max_length=100)
    description = models.TextField(max_length=10000)
    access_token = models.CharField(max_length=100, default=generate_access_token)

    def __str__(self):
        return self.name

    @property
    def get_avg_rating(self):
        return self.company_ratings.aggregate(Avg("value", default=0))["value__avg"]

class Rating(models.Model):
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
        instance = super().from_db(db, field_names, values)
        instance._loaded_values = dict(
            zip(field_names, (value for value in values if value is not models.DEFERRED))
        )
        return instance

    def save(self, **kwargs):
        if (not self._state.adding):
            if (self.jobseeker_id != self._loaded_values["jobseeker_id"]):
                raise ValueError("Updating the value of jobseeker is not allowed")
            elif (self.company_id != self._loaded_values["company_id"]):
                raise ValueError("Updating the value of company is not allowed")
            elif (self.created_at != self._loaded_values["created_at"]):
                raise ValueError("Updating the value of created_at is not allowed")
        super().save(**kwargs)

    def get_absolute_url(self):
        return reverse('rating_view', args=[self.pk])
