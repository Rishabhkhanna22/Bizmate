from django.db import models

from secrets import token_urlsafe

def generate_access_token():
    return token_urlsafe()

class Company(models.Model):
    name = models.CharField(max_length=100)
    description = models.TextField(max_length=10000)
    access_token = models.CharField(max_length=100, default=generate_access_token)

    def __str__(self):
        return self.name