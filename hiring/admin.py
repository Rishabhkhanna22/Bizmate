from django.contrib import admin
from hiring.models import JobPosting, Jobseeker, Favourite, Application, Notification, Employer, Sector, Availabilities, Location, Interview, InterviewSlot, Education, Company, AdminActivityLog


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
    list_display = ('skills', 'location', 'experience', 'education', 'cv_file')

# Simple registration for models without customization

admin.site.register(Company)
admin.site.register(Employer)
admin.site.register(Sector)
admin.site.register(Availabilities)
admin.site.register(Location)
admin.site.register(Education)
admin.site.register(AdminActivityLog)
admin.site.register(Interview)
admin.site.register(InterviewSlot)

# Custom admin for JobPosting model
@admin.register(JobPosting)
class JobAdmin(admin.ModelAdmin):
    list_display = ("title", "company", "location", "salary", "application_is_open", "created_at")
    search_fields = ("title", "company", "location")
    list_filter = ("application_is_open", "availabilities")
    ordering = ("-created_at",)  # Order by newest jobs first
    filter_horizontal = ("availabilities",)  # For ManyToMany fields

class EmployerAdmin(admin.ModelAdmin):
    list_display = ("employer_id")
