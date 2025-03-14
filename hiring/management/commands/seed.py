import random

from faker import Faker

from django.core import management
from django.core.management.base import BaseCommand
from django.core.management.commands import loaddata
from django.conf import settings
from django.contrib.auth.models import User
from django.db import transaction
from django.utils.timezone import now

from hiring.models import (
    Jobseeker, Employer, Company, JobPosting, Application, Favourite,
    Sector, Availability, Location, Education,
)


class Command(BaseCommand):
    """Command to (unseed and) seed database."""

    ADMIN_USER_COUNT = 5
    JOBSEEKER_COUNT = 50
    COMPANY_COUNT = 10
    EMPLOYERS_PER_COMPANY_COUNT = 10
    DEFAULT_PASSWORD = "Password123"
    help = 'Seed the database with sample data'
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fake = Faker()

    # Argument to flush the database before seeding 
    def add_arguments(self, parser):
        parser.add_argument(
            '--flush',
            action='store_true',
            help='Delete all existing data before seeding',
        )

    # If the flush argument passes, delete all existing data
    def handle(self, *args, **options):
        if options['flush']:
            self.stdout.write("Flushing database...")
            User.objects.all().delete()
            Jobseeker.objects.all().delete()
            Employer.objects.all().delete()
            Company.objects.all().delete()
            JobPosting.objects.all().delete()
            Application.objects.all().delete()
            Favourite.objects.all().delete()

        self.install_fixtures()
        self.seed_admin_users()
        self.seed_jobseekers()
        self.seed_companies()
        self.seed_employers()

        # # Create job postings 
        # self.stdout.write(self.style.SUCCESS("Creating job postings..."))
        # jobs = self.create_jobs(companies, employers)

        # # Create favourites 
        # self.stdout.write(self.style.SUCCESS("Creating favourites..."))
        # self.create_favourites(jobseekers, jobs)

        # # Create job applications
        # self.stdout.write(self.style.SUCCESS("Creating applications..."))
        # self.create_applications(jobseekers, jobs)

        # # Create notifications
        # self.stdout.write(self.style.SUCCESS("Creating notifications..."))
        # self.create_notifications()

        self.stdout.write(self.style.SUCCESS("Seeding completed!"))

    def install_fixtures(self):
        """Seed static data for User, Sector, Availability, Location, and Education."""
        self.stdout.write(self.style.SUCCESS("Seeding static data..."))
        management.call_command(loaddata.Command(), "fixtures.json")

    def generate_user_data(self):
        first_name, last_name = self.fake.first_name(), self.fake.last_name()
        return {
            "username": f"{first_name.lower()}{random.randint(1,1000)}",
            "email": f"{first_name.lower()}.{last_name.lower()}{random.randint(1, 1000)}@example.com",
            "first_name": first_name,
            "last_name": last_name,
        }

    def create_user(self, data=None):
        if data is None:
            data = self.generate_user_data()
        try:
            return User.objects.create_user(**{**data, "password": self.DEFAULT_PASSWORD})
        except:
            pass

    def seed_admin_users(self):
        """Seed admin users."""
        self.stdout.write(self.style.SUCCESS("Seeing admin users..."))
        for i in range(1, self.ADMIN_USER_COUNT + 1):
            print(f"Seeding admin user {i}/{self.ADMIN_USER_COUNT}", end="\r")
            self.create_user({**self.generate_user_data(), "is_superuser": True, "is_staff": True})
        clear_line()

    def seed_jobseekers(self):
        """Seed job seekers."""
        self.stdout.write(self.style.SUCCESS("Seeding job seekers..."))
        for i in range(1, self.JOBSEEKER_COUNT + 1):
            print(f"Seeding job seeker {i}/{self.JOBSEEKER_COUNT}", end="\r")
            if (user := self.create_user()) is not None:
                Jobseeker.objects.create(
                    user=user,
                    sector=Sector.objects.order_by("?").first(),
                    availability=Availability.objects.order_by("?").first(),
                    location=Location.objects.order_by("?").first(),
                    education=Education.objects.order_by("?").first(),
                    experience="Python, Django, JavaScript",
                    skills="Teamwork, Communication",
                    cv_file=None,
                )
        clear_line()

    def seed_companies(self):
        """Seed companies."""
        self.stdout.write(self.style.SUCCESS("Seeding companies..."))
        for i in range(1, self.COMPANY_COUNT + 1):
            print(f"Seeding company {i}/{self.COMPANY_COUNT}", end="\r")
            Company.objects.get_or_create(
                name=self.fake.company(),
                description="\n\n".join(self.fake.texts(
                    nb_texts=random.choice(range(1, 9)),
                    max_nb_chars=500,
                )),
            )
        clear_line()

    def seed_employers(self):
        """Seed employers."""
        self.stdout.write(self.style.SUCCESS("Seeding employers..."))
        companies = Company.objects.exclude(id=1)
        num_companies = len(companies)
        # For each company...
        for i, company in enumerate(companies, start=1):
            for j in range(1, self.EMPLOYERS_PER_COMPANY_COUNT + 1):
                print(f"Seeding employer {j}/{self.EMPLOYERS_PER_COMPANY_COUNT} for company {i}/{num_companies}", end="\r")
                # Create a user
                if (user := self.create_user()) is not None:
                    # Create employer entry (make first employer the manager)
                    Employer.objects.create(
                        user=user,
                        company_name=company,
                        about=self.fake.text(max_nb_chars=300),
                        is_manager=j == 0,
                    )
                clear_line()

    # Create job postings for each employer
    def create_jobs(self, companies, employers):
        jobs = []
        for i in range(50):  # Creating 10 job postings
            job = JobPosting.objects.create(
                title=f"Job {i+1}",
                company=companies[random.randint(0, len(companies)-1)],
                description="This is a sample job description.",
                salary=random.randint(30000, 100000),
                sector=Sector.objects.order_by("?").first(),
                location=Location.objects.order_by("?").first(),
                minimum_criteria=Education.objects.order_by("?").first(),
                desired_criteria=Education.objects.order_by("?").first(),
                application_is_open=True,
                created_by=employers[random.randint(0, len(employers)-1)].user
            )
            jobs.append(job)

        return jobs

    # Create favourites for jobseekers
    def create_favourites(self, jobseekers, jobs):
        for jobseeker in jobseekers:
            fav_jobs = random.sample(jobs, 3)
            for job in fav_jobs:
                Favourite.objects.get_or_create(job_seeker=jobseeker, job_posting=job)

    # Create job applications for jobseekers
    def create_applications(self, jobseekers, jobs):
        for jobseeker in jobseekers:
            applied_jobs = random.sample(jobs, 2)
            for job in applied_jobs:
                Application.objects.get_or_create(jobseeker=jobseeker, job_posting=job)

    # Generate sample notifications
    def create_notifications(self):
        try:
            from hiring.models.notification import Notification
        except ImportError:
            print("Notification model not found, skipping notification seeding.")
            return

        users = User.objects.all()
        for user in users:
            Notification.objects.create(recipient=user, type="Application Submitted", created_at=now())


def clear_line():
    """Delete line in terminal."""
    print(f"\r{' ' * 50}", end="\r", flush=True)
