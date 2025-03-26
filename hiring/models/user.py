import fitz

from django.db import models
from django.contrib.auth.models import User
from django.db.models import Count
from django.core.validators import FileExtensionValidator
import fitz
import uuid

from hiring.models.job import JobPosting
from hiring.models.preferences import Sector, Availability, Location, Education


class BaseUser(models.Model):
    """Abstract base model for users."""

    user = models.OneToOneField(User, on_delete=models.CASCADE)
    is_verified = models.BooleanField(default=False)
    verification_token = models.UUIDField(default=uuid.uuid4, unique=True,  editable=False)  #generates unique token for verification
    profile_picture = models.ImageField(upload_to='profile_pics/', null=True, blank=True, verbose_name="Profile Picture")

    class Meta:
        abstract = True


class Jobseeker(BaseUser):
    """Jobseeker model inheriting from BaseUser."""

    sector = models.ForeignKey("Sector", on_delete=models.SET_NULL, null=True, blank=True, verbose_name="Preferred Sector")
    availability = models.ForeignKey("Availability", on_delete=models.SET_NULL, null=True, blank=True)
    location = models.ForeignKey("Location", on_delete=models.SET_NULL, null=True, blank=True)

    highest_education_achieved = models.ForeignKey("Education", on_delete=models.SET_NULL, null=True, blank=True, verbose_name="Highest Education Achieved")
    highschool_name = models.CharField(max_length=255, blank=True, null=True, verbose_name="HighSchool Name")
    highschool_start_date = models.DateField(blank=True, null=True, verbose_name="HighSchool Start Date")
    highschool_end_date = models.DateField(blank=True, null=True, verbose_name="HighSchool End Date")
    highschool_grades = models.TextField(max_length=255, blank=True)

    university_name = models.CharField(max_length=255, blank=True, null=True, verbose_name="University/College Name")
    university_degree = models.CharField(max_length=255, blank=True, null=True, verbose_name="University/College Degree")
    university_start_date = models.DateField(blank=True, null=True, verbose_name="University Start Date")
    university_end_date = models.DateField(blank=True, null=True, verbose_name="University End Date or Expected End Date")
    university_grade = models.CharField(max_length=100, blank=True, null=True, verbose_name="Grade Achieved/Expected")

    experience = models.TextField(blank=True)

    skills = models.TextField(blank=True, null=True)
    aditional_information = models.TextField(blank=True)
    cv_file = models.FileField(upload_to='cv_files/', null=True, blank=True, verbose_name="CV File", validators=[FileExtensionValidator(allowed_extensions=["pdf"])])
    parsed_cv_data = models.TextField(blank=True, null=True)
    profile_completed = models.BooleanField(default=False)

    class Meta:
        verbose_name = 'Jobseeker'
        verbose_name_plural = 'Jobseekers'

    def __str__(self):
        return f"Jobseeker: {self._get_fullname}"

    @property
    def _get_fullname(self):
        return f"{self.user.first_name} {self.user.last_name}"

    @property
    def favourite_jobs(self):
        return JobPosting.objects.filter(favourite__job_seeker=self)

    @property
    def applied_jobs(self):
        return JobPosting.objects.filter(application__jobseeker=self)

    @property
    def total_jobs_applied(self):
        return self.applied_jobs.count()

    @property
    def total_jobs_saved(self):
        return self.favourite_jobs.count()

    @property
    def average_response_rate(self):
        applied_count = self.total_jobs_applied
        interview_count = self.applied_jobs.filter(application__status='IN').count()
        return (interview_count / applied_count) * 100 if applied_count > 0 else 0

    @property
    def top_industries(self):
        return (
        self.applied_jobs.exclude(sector__isnull=True)  # Exclude jobs without sectors
        .values('sector__name')  # Fetch sector name instead of ID
        .annotate(sector_count=Count('sector'))
        )

    def get_skills_list(self):
        return [skill.strip() for skill in self.skills.split(",")] if self.skills else None

    def get_experience_list(self):
        return [experience.strip() for experience in self.experience.split(",")] if self.experience else None

    def get_skills_list(self):
        return [skill.strip() for skill in self.skills.split(",")] if self.skills else []

    def get_experience_list(self):
        return [experience.strip() for experience in self.experience.split(",")] if self.experience else []

    def parse_cv(self):
        # Extracts data from the uploaded CV file
        if self.cv_file:
            try:
                doc = fitz.open(self.cv_file.path)
                text = "\n".join([page.get_text() for page in doc])
                self.parsed_cv_data = text
                self.save()
            except Exception as e:
                self.parsed_cv_data = f"Error parsing CV: {e}"

    def get_profile_completion_percentage(self):
        required_fields = [self.sector, self.availability, self.location, self.highest_education_achieved, self.experience, self.skills, self.cv_file]
        completed_fields = sum(1 for field in required_fields if field)
        return (completed_fields / len(required_fields)) * 100


    def get_fullname(self):
        return f"{self.user.first_name} {self.user.last_name}"



class Employer(BaseUser):
    """Employer model inheriting from BaseUser."""

    company_name = models.ForeignKey("Company", on_delete=models.CASCADE)
    about = models.TextField(max_length=500)
    is_manager = models.BooleanField(default=False)
    saved_jobseekers = models.ManyToManyField(Jobseeker, related_name="saved_by_employers", blank=True)

    class Meta:
        verbose_name = 'Employer'
        verbose_name_plural = 'Employers'

    def __str__(self):
        return f"Employer: {self.company_name.name} - {self.full_name}"

    @property
    def full_name(self):
        return f"{self.user.first_name} {self.user.last_name}"

class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    email_verified = models.BooleanField(default=False)

    def __str__(self):
        return self.user.username
