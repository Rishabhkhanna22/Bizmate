from django.contrib import admin
from .models import JobPosting, JobSeeker, Favourite, Application

admin.site.register(JobPosting)
admin.site.register(JobSeeker)
admin.site.register(Favourite)
admin.site.register(Application)
