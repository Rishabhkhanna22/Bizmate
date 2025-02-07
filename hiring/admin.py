from django.contrib import admin
from .models import JobPosting, Jobseeker, Favourite, Application, Notification,  Employer, DaysOfWeek, RemoteOptions, JobType, JobListing

admin.site.register(JobPosting)
admin.site.register(Favourite)
admin.site.register(Application)

@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ('recipient', 'type', 'created_at', 'is_read',)
    list_filter = ('is_read',)
    search_fields = ('recipient',)

# Register your models here.
@admin.register(Jobseeker)
class JobseekerAdmin(admin.ModelAdmin):
    """Admin configuration for the Booking model."""
    
    # Fields to display in the admin list view
    list_display = ('first_name', 'last_name', 'skills', 'location', 'experience', 'education', 'cv_file')

# Simple registration for models without customization

admin.site.register(Employer)
admin.site.register(DaysOfWeek)
admin.site.register(RemoteOptions)
admin.site.register(JobType)

# Custom admin for JobListing model
@admin.register(JobListing)
class JobAdmin(admin.ModelAdmin):
    list_display = ("title", "company", "location", "salary_format", "salary", "application_is_open", "created_at")
    search_fields = ("title", "company", "location")
    list_filter = ("application_is_open", "salary_format", "job_types", "remote_options")
    ordering = ("-created_at",)  # Order by newest jobs first
    filter_horizontal = ("job_types", "remote_options", "days_of_week")  # For ManyToMany fields
