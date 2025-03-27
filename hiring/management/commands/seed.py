import random
import os
import json
from time import perf_counter

from faker import Faker

from django.apps import apps
from django.core import management
from django.core.management.base import BaseCommand
from django.core.management.commands import loaddata
from django.conf import settings
from django.contrib.auth.hashers import make_password
from django.contrib.auth.models import User
from datetime import timedelta
from django.utils import timezone

from hiring.models import (
    Jobseeker, Employer, Company, Rating, JobPosting, Application, Favourite,
    Sector, Availability, Location, Education, Notification, AdminActivityLog, 
    InterviewSlot, Interview
)


class Command(BaseCommand):
    """
    Command to (unseed and) seed database.

    Optimisations made to speed up seeding:
    1. Hash password once and use create instead of create_user
    2. Use bulk_create to create objects and m2m relationships (except saved jobseekers)
    """

    ADMIN_USER_COUNT = 10
    JOBSEEKER_COUNT = 200
    COMPANY_COUNT = 40
    EMPLOYERS_PER_COMPANY = 10
    JOB_POSTINGS_PER_COMPANY = 30
    LOGS_PER_ADMIN = 50


    # Use // 2 to calculate some constants since it would be unusual if
    #     e.g. a job seeker favourited all job postings
    MAX_SAVED_JOBSEEKERS_PER_EMPLOYER = min(50, JOBSEEKER_COUNT // 2)
    MAX_AVAILABILITIES_PER_JOB_POSTING = min(3, len(Availability.AvailabilityChoices.choices))
    TOTAL_JOB_POSTINGS = COMPANY_COUNT * JOB_POSTINGS_PER_COMPANY
    MAX_FAVOURITES_PER_JOBSEEKER = min(250, TOTAL_JOB_POSTINGS // 2)
    MAX_INVITATIONS_PER_JOBSEEKER = min(5, TOTAL_JOB_POSTINGS // 2)
    MAX_APPLICATIONS_PER_JOBSEEKER = min(150, TOTAL_JOB_POSTINGS // 2)

    DEFAULT_PASSWORD = "Password123"
    DEFAULT_PASSWORD_HASH = make_password(DEFAULT_PASSWORD)

    help = 'Seed the database with sample data'

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fake = Faker()
        self.models = [User, *apps.get_app_config("hiring").get_models()]

        print("Loading skills from JSON file...", end="\r")
        with open(os.path.join(settings.BASE_DIR, "data", "skills.json"), "r") as f:
            self.skills = json.load(f)
        clear_line()

    def add_arguments(self, parser):
        """Command arguments."""
        parser.add_argument(
            "--flush",
            action="store_true",
            help="Delete all existing data before seeding",
        )
        parser.add_argument(
            "--no-count",
            action="store_true",
            help="Don't count database entries after seeding",
        )

    def handle(self, *args, **kwargs):
        """Run command."""

        # If the flush argument passes, delete all existing data
        if kwargs['flush']:
            self.stdout.write(self.style.WARNING("Flushing database..."))
            for model in self.models:
                model.objects.all().delete()
        else:
            self.print_info("[Optional] Use --flush to delete all data before seeding")

        self.install_fixtures()
        self.get_preferences()

        start_time = perf_counter()
        self.seed_admin_users()
        self.seed_jobseekers()
        self.seed_companies()
        self.seed_employers()
        self.seed_employer_saved_jobseekers()
        self.seed_job_postings()
        self.seed_job_posting_availabilities()
        self.seed_favourites()
        self.seed_invitations()
        self.seed_applications()
        self.seed_ratings()
        self.seed_admin_activity_logs()
        end_time = perf_counter()
        self.print_info("\n------ SEEDING COMPLETE ------")

        if not kwargs["no_count"]:
            print()
            self.total = 0
            self.print_database_counts()
            print()
            self.print_success(f"Seeded \033[34m{self.total:,}\033[32m objects in \033[35m{round(end_time - start_time, 3):,}s\n")

    def install_fixtures(self):
        """Seed database fixtures."""
        self.print_success("Seeding fixtures...")
        management.call_command(loaddata.Command(), os.path.join("data", "fixtures.json"))

    def get_preferences(self):
        """Get Sector, Availabilities, Location, Education objects."""
        self.sectors = Sector.objects.all()
        self.availabilities = Availability.objects.all()
        self.locations = Location.objects.all()
        self.educations = Education.objects.all()
        self.education_levels = {ed.level: ed for ed in self.educations}

    def seed_admin_users(self):
        """Seed admin users."""
        self.print_success("Seeding admin users...")
        for i in range(1, self.ADMIN_USER_COUNT + 1):
            print(f"Generating admin user {i}/{self.ADMIN_USER_COUNT}", end="\r")
            self.create_user({**self.generate_user_data(), "is_superuser": True, "is_staff": True})
        clear_line()

    def seed_jobseekers(self):
        """Seed job seekers."""
        self.print_success("Seeding job seekers...")
        jobseekers_to_create = []
        for i in range(1, self.JOBSEEKER_COUNT + 1):
            print(f"Generating job seeker {i}/{self.JOBSEEKER_COUNT}", end="\r")
            # Create a user
            if (user := self.create_user()) is not None:
                # Add job seeker
                j = Jobseeker(
                    user=user,
                    sector=random.choice(self.sectors),
                    availability=random.choice(self.availabilities),
                    location=random.choice(self.locations),
                    highest_education_achieved=random.choice(self.educations),
                    experience="Teamwork, Communication",
                    skills=", ".join(random.sample(self.skills, random.randint(10, 30))),
                    cv_file=None,
                )
                jobseekers_to_create.append(j)
            clear_line()
        print(f"Inserting job seekers into database...", end="\r")
        Jobseeker.objects.bulk_create(jobseekers_to_create, ignore_conflicts=True)
        clear_line()

    def seed_companies(self):
        """Seed companies."""
        self.print_success("Seeding companies...")
        companies_to_create = []
        for i in range(1, self.COMPANY_COUNT + 1):
            print(f"Generating company {i}/{self.COMPANY_COUNT}", end="\r")
            # Add company
            c = Company(
                name=self.fake.company(),
                description=self.generate_paragraphs(num_paragraphs=random.randint(1, 10)),
            )
            companies_to_create.append(c)
            clear_line()
        print(f"Inserting companies into database...", end="\r")
        Company.objects.bulk_create(companies_to_create, ignore_conflicts=True)
        clear_line()

    def seed_employers(self):
        """Seed employers."""
        self.print_success("Seeding employers...")
        companies = Company.objects.exclude(id=1)
        employers_to_create = []
        # For each company...
        for i, company in enumerate(companies, start=1):
            for j in range(1, self.EMPLOYERS_PER_COMPANY + 1):
                print(f"Generating employer {j}/{self.EMPLOYERS_PER_COMPANY} for company {i}/{len(companies)}", end="\r")
                # Create a user
                if (user := self.create_user()) is not None:
                    # Add employer (make first employer the manager)
                    e = Employer(
                        user=user,
                        company_name=company,
                        about=self.generate_paragraphs(
                            num_paragraphs=random.randint(1, 3),
                            num_sentences=random.randint(2, 4),
                        ),
                        is_manager=j == 1,
                    )
                    employers_to_create.append(e)
                clear_line()
        print(f"Inserting employers into database...", end="\r")
        Employer.objects.bulk_create(employers_to_create, ignore_conflicts=True)
        clear_line()

    def seed_employer_saved_jobseekers(self):
        """Seed saved jobseekers."""
        self.print_success("Seeding saved job seekers...")
        # Get employers to update
        all_employers = Employer.objects.all()
        # Get all job seekers
        all_jobseekers = list(Jobseeker.objects.all())

        # For each employer...
        for i, employer in enumerate(all_employers, start=1):
            print(f"Adding saved job seekers for employer {i}/{len(all_employers)}", end="\r")
            # Skip if no Jobseekers
            if not all_jobseekers:
                continue

            # Pick a random number of jobseekers to save
            jobseekers_to_add = random.sample(
                all_jobseekers,
                random.randint(1, self.MAX_SAVED_JOBSEEKERS_PER_EMPLOYER)
            )

            employer.saved_jobseekers.add(*jobseekers_to_add)

        clear_line()

    def seed_job_postings(self):
        """Seed job postings."""
        self.print_success("Seeding job postings...")
        # Create job postings for all companies except the fixture (Meta)
        companies = Company.objects.exclude(id=1)
        job_postings_to_create = []
        # For each company...
        for i, company in enumerate(companies, start=1):
            # Get all employers in company
            employers = company.employer_set.all()
            for j in range(1, self.JOB_POSTINGS_PER_COMPANY + 1):
                print(f"Generating job posting {j}/{self.JOB_POSTINGS_PER_COMPANY} for company {i}/{len(companies)}", end="\r")
                # Add job posting
                minimum_criteria = random.choice(self.educations)
                j = JobPosting(
                    title=self.fake.job()[:50].strip(),
                    company=company,
                    description=self.generate_paragraphs(num_paragraphs=random.randint(1, 10)),
                    salary=random.randrange(20_000, 250_000, 1_000),
                    sector=random.choice(self.sectors),
                    location=random.choice(self.locations),
                    minimum_criteria=minimum_criteria,
                    desired_criteria=self.education_levels[random.randint(minimum_criteria.level, max(self.education_levels))],
                    created_by_id=random.choice(employers).user_id,
                )
                job_postings_to_create.append(j)
                clear_line()
        print(f"Inserting job postings into database...", end="\r")
        JobPosting.objects.bulk_create(job_postings_to_create, ignore_conflicts=True)
        clear_line()

    def seed_job_posting_availabilities(self):
        """Add availabilities to job postings. Update all many-to-many fields at same time."""
        # Get job postings to update (all except fixtures)
        job_postings = JobPosting.objects.exclude(company_id=1)
        availability_ids = [a.id for a in self.availabilities]
        # Get through model (intermediary table between JobPosting and Availabilities)
        Relationship = JobPosting.availabilities.through
        relationships_to_create = []
        # Set job availabilities
        for i, job_posting in enumerate(job_postings, start=1):
            print(f"Generating availabilities for job posting {i}/{len(job_postings)}", end="\r")
            # Set random availabilities for job posting
            availability_ids_to_add = random.sample(availability_ids, random.randint(1, self.MAX_AVAILABILITIES_PER_JOB_POSTING))
            # Add availabilities
            for a_id in availability_ids_to_add:
                r = Relationship(jobposting_id=job_posting.id, availability_id=a_id)
                relationships_to_create.append(r)
            clear_line()
        print(f"Inserting job posting availabilities into database...", end="\r")
        Relationship.objects.bulk_create(relationships_to_create, ignore_conflicts=True)
        clear_line()

    def seed_favourites(self):
        """Seed favourite job postings."""
        self.print_success("Seeding favourites...")
        all_jobseekers = Jobseeker.objects.all()
        all_jobs = list(JobPosting.objects.all())
        favourites_to_create = []
        # For each job seeker...
        for i, jobseeker in enumerate(all_jobseekers, start=1):
            # Get random job postings to favourite
            jobs = random.sample(all_jobs, random.randint(1, self.MAX_FAVOURITES_PER_JOBSEEKER))
            # For each job posting...
            for j, job_posting in enumerate(jobs, start=1):
                print(f"Generating favourite {j}/{len(jobs)} for job seeker {i}/{len(all_jobseekers)}", end="\r")
                # Add favourite
                f = Favourite(job_seeker=jobseeker, job_posting=job_posting)
                favourites_to_create.append(f)
                clear_line()
        print(f"Inserting favourites into database...", end="\r")
        Favourite.objects.bulk_create(favourites_to_create, ignore_conflicts=True)
        clear_line()

    def seed_invitations(self):
        """Seed a few invitations to apply for a job for each user."""
        self.print_success("Seeding invitations...")
        all_jobs = list(JobPosting.objects.all())
        # Get all users that are job seekers
        users = User.objects.filter(id__in=Jobseeker.objects.values_list("user_id", flat=True))
        invitations_to_create = []
        # For each user...
        for i, user in enumerate(users, start=1):
            # Get random job postings to invite users to apply for
            jobs = random.sample(all_jobs, random.randint(1, self.MAX_INVITATIONS_PER_JOBSEEKER))
            # For each job posting...
            for j, job_posting in enumerate(jobs, start=1):
                print(f"Generating invitation {j}/{len(jobs)} for user {i}/{len(users)}", end="\r")
                # Add invite
                n = Notification(
                    recipient=user,
                    type=Notification.INVITE,
                    job_posting=job_posting
                )

                invitations_to_create.append(n)
                clear_line()
        print(f"Inserting invitations into database...", end="\r")
        Notification.objects.bulk_create(invitations_to_create, ignore_conflicts=True)
        clear_line()

    def seed_applications(self):
        """Seed job applications."""
        self.print_success("Seeding applications...")
        all_jobseekers = Jobseeker.objects.all()
        all_jobs = list(JobPosting.objects.all())
        applications_to_create = []
        # For each job seeker...
        for i, jobseeker in enumerate(all_jobseekers, start=1):
            # Get random job postings to apply for
            jobs = random.sample(all_jobs, random.randint(1, self.MAX_APPLICATIONS_PER_JOBSEEKER))
            # For each job posting...
            for j, job_posting in enumerate(jobs, start=1):
                print(f"Generating application {j}/{len(jobs)} for job seeker {i}/{len(all_jobseekers)}", end="\r")
                # Add application
                a = Application(jobseeker=jobseeker, job_posting=job_posting, status=random.choice(Application.Status.values))
                applications_to_create.append(a)
                clear_line()
        print(f"Inserting applications into database...", end="\r")
        Application.objects.bulk_create(applications_to_create, ignore_conflicts=True)
        clear_line()

    def seed_ratings(self):
        """Seed company ratings."""
        self.print_success("Seeding ratings...")
        all_companies = Company.objects.all()
        all_jobseekers = list(Jobseeker.objects.all())
        ratings_to_create = []
        # For each company...
        for i, company in enumerate(all_companies, start=1):
            # Get random job seekers to rate company
            jobseekers = random.sample(all_jobseekers, random.randint(1, self.JOBSEEKER_COUNT))
            # For each job seeker...
            for j, jobseeker in enumerate(jobseekers, start=1):
                print(f"Generating rating {j}/{len(jobseekers)} for company {i}/{len(all_companies)}", end="\r")
                # Add rating
                r = Rating(jobseeker=jobseeker, company=company, value=random.randint(1, 5))
                ratings_to_create.append(r)
                clear_line()
        print(f"Inserting ratings into database...", end="\r")
        Rating.objects.bulk_create(ratings_to_create, ignore_conflicts=True)
        clear_line()

    def seed_admin_activity_logs(self):
        """Seed admin activity logs."""
        self.print_success("Seeding admin activity logs...")
        all_admin_users = User.objects.filter(is_staff=True)
        action_types = [a[0] for a in AdminActivityLog.ACTION_TYPES]
        logs_to_create = []
        models_admin_accessible = Jobseeker, JobPosting, Employer, Company
        # For each admin user...
        for i, user in enumerate(all_admin_users, start=1):
            # Create some random activity logs
            for j in range(1, self.LOGS_PER_ADMIN + 1):
                print(f"Generating admin activity log {j}/{self.LOGS_PER_ADMIN} for user {i}/{len(all_admin_users)}", end="\r")
                # Add log
                log = AdminActivityLog(
                    admin_user=user,
                    action_type=random.choice(action_types),
                    object_repr=random.choice(models_admin_accessible).__name__,
                )
                logs_to_create.append(log)
                clear_line()
        print(f"Inserting admin activity logs into database...", end="\r")
        AdminActivityLog.objects.bulk_create(logs_to_create, ignore_conflicts=True)
        clear_line()

    def seed_interviews(self):
        """Seed interviews."""
        self.print_success("Seeding interviews...")

        jobseekers = Jobseeker.objects.all()
        employers = Employer.objects.all()

        if not InterviewSlot.objects.exists():
            for employer in employers:
                for i in range(5):  # Create 5 slots per employer as an example
                    random_date = timezone.now().date() + timedelta(days=random.randint(1, 30))
                    random_time = timezone.now().replace(hour=random.randint(9, 17), minute=random.randint(0, 59)).time()
                    InterviewSlot.objects.create(
                        recruiter=employer,
                        date=random_date,
                        time=random_time,
                        available=True,
                    )

        available_slots = list(InterviewSlot.objects.filter(available=True))


        interviews_to_create = []
        for i, jobseeker in enumerate(jobseekers, start=1):
                employer = random.choice(employers)
                slot = random.choice(available_slots)
                random_time = timezone.now() + timedelta(days=random.randint(1, 30))

                interview = Interview(
                    jobseeker=jobseeker,
                    employer=employer,
                    slot=slot,
                    scheduled_time=random_time,
                    status=random.choice(["Scheduled", "Completed", "Canceled"]),
                )
                interviews_to_create.append(interview)

                # Mark slot as unavailable after assigning it, but leave some slots available for testing
                slot.available = False
                slot.save()
                available_slots.remove(slot)

                print(f"Generating interview {i}/{len(jobseekers)}", end="\r")
                clear_line()

        #Manually create some available slots for testing
        if len(available_slots) < 5:
            for employer in employers:
                for _ in range(5):
                    random_date = timezone.now().date() + timedelta(days=random.randint(1, 30))
                    random_time = timezone.now().replace(hour=random.randint(9, 17), minute=random.randint(0, 59)).time()
                    InterviewSlot.objects.create(
                        recruiter=employer,
                        date=random_date,
                        time=random_time,
                        available=True,
                    )



    """Helpers"""


    def print_success(self, text):
        """Print text in bold and green foreground color."""
        self.stdout.write(self.style.SUCCESS(f"{text}\033[0m"))

    def print_info(self, text):
        """Print text in bold and blue foreground color."""
        self.stdout.write(f"\033[1m\033[34m{text}\033[0m")

    def generate_paragraphs(self, num_paragraphs=3, num_sentences=5, num_words=20):
        """
        Generate paragraphs of random text with control over paragraph length and sentence length.

        num_paragraphs: Number of paragraphs to generate.
        num_sentences: Number of sentences in a paragraph.
        num_words: Number of words in a sentence.
        """
        paragraphs = []
        for i in range(num_paragraphs):
            sentences = []
            for j in range(num_sentences):
                sentences.append(self.fake.sentence(nb_words=num_words))
            paragraph = " ".join(sentences)
            paragraphs.append(paragraph)
        return "\r\n\r\n".join(paragraphs)

    def generate_user_data(self):
        """Generate random username, email, first name, last name."""
        first_name, last_name = self.fake.first_name(), self.fake.last_name()
        email = f"{first_name.lower()}.{last_name.lower()}{random.randint(1, 1000)}@example.com"
        return {
            "username": email, # Username same as email
            "email": email,
            "first_name": first_name,
            "last_name": last_name,
        }

    def create_user(self, data=None):
        """Create a user."""
        if data is None:
            data = self.generate_user_data()
        try:
            return User.objects.create(**{**data, "password": self.DEFAULT_PASSWORD_HASH, "is_active": True})
        except:
            pass

    def print_database_counts(self):
        """Show counts of all models."""
        self.stdout.write("\033[1m\033[35mDatabase Counts")
        for model in self.models:
            self.total += (count := model.objects.count())
            self.print_info(f"{count:,} \033[32m{model.__name__}s")
        self.total += (count := Employer.saved_jobseekers.through.objects.count())
        self.print_info(f"{count:,} \033[35mM2M \033[32mEmployer \033[35m<-> \033[32mSaved Jobseekers")
        self.total += (count := JobPosting.availabilities.through.objects.count())
        self.print_info(f"{count:,} \033[35mM2M \033[32mJobPosting \033[35m<-> \033[32mAvailabilities")


def clear_line():
    """Delete line in terminal."""
    print(f"\r{' ' * 55}", end="\r", flush=True)
