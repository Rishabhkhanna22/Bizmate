from django.contrib import admin
from .models import Jobseeker

# Register your models here.
@admin.register(Jobseeker)
class JobseekerAdmin(admin.ModelAdmin):
    """Admin configuration for the Booking model."""
    
    # Fields to display in the admin list view
    list_display = ('first_name', 'last_name', 'skills', 'location', 'experience_level')
    