import fitz

from django.db import models
from django.contrib.auth.models import User
from django.db.models import Count
from django.core.validators import FileExtensionValidator
import fitz
import uuid

from hiring.models.job import JobPosting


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
    availabilities = models.ForeignKey("Availabilities", on_delete=models.SET_NULL, null=True, blank=True)
    location = models.ForeignKey("Location", on_delete=models.SET_NULL, null=True, blank=True)
    education = models.ForeignKey("Education", on_delete=models.SET_NULL, null=True, blank=True, verbose_name="Education Level")
    experience = models.TextField(blank=True)
    skills = models.TextField(blank=True)
    cv_file = models.FileField(upload_to='cv_files/', null=True, blank=True, verbose_name="CV File", validators=[FileExtensionValidator(allowed_extensions=["pdf"])])
    parsed_cv_data = models.TextField(blank=True, null=True)
    profile_completed = models.BooleanField(default=False)
    total_points = models.IntegerField(default=0)  # Track total points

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

    def get_skills(self):
        return [skill.strip() for skill in self.skills.split(",")] if self.skills else []

    def get_experience(self):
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
                print(f"Error parsing CV: {e}")

    def is_profile_complete(self):
        required_fields = [self.sector, self.availabilities, self.location, self.education, self.experience, self.skills, self.cv_file]
        return all(required_fields)

    def get_profile_completion_percentage(self):
        required_fields = [self.sector, self.availabilities, self.location, self.education, self.experience, self.skills, self.cv_file]
        completed_fields = sum(1 for field in required_fields if field)
        return (completed_fields / len(required_fields)) * 100

    def complete_profile(self):
        if not self.profile_completed and self.is_profile_complete():
            self.profile_completed = True
            self.save()

    def get_fullname(self):
        return f"{self.user.first_name} {self.user.last_name}"



class Employer(BaseUser):
    """Employer model inheriting from BaseUser."""

    company_name = models.ForeignKey("Company", on_delete=models.CASCADE)
    about = models.TextField(max_length=500)
    is_manager = models.BooleanField(default=False)
    saved_jobseekers = models.ManyToManyField(Jobseeker, related_name="saved_by_employers")

    class Meta:
        verbose_name = 'Employer'
        verbose_name_plural = 'Employers'

    def __str__(self):
        return f"Employer: {self.company_name.name} - {self.full_name}"

    @property
    def full_name(self):
        return f"{self.user.first_name} {self.user.last_name}"
