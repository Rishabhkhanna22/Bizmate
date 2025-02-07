from django.contrib import admin
from .models import JobPosting, JobSeeker, Favourite, Application

admin.site.register(JobPosting)
admin.site.register(JobSeeker)
admin.site.register(Favourite)
admin.site.register(Application)

@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ('recipient', 'type', 'created_at', 'is_read',)
    list_filter = ('is_read',)
    search_fields = ('recipient',)
from .models import Jobseeker

# Register your models here.
@admin.register(Jobseeker)
class JobseekerAdmin(admin.ModelAdmin):
    """Admin configuration for the Booking model."""

    # Fields to display in the admin list view
    list_display = ('first_name', 'last_name', 'skills', 'location', 'experience_level')
