import django.core.validators
import django.db.models.deletion
import django.utils.timezone
import hiring.models.company
from django.conf import settings
from django.db import migrations, models


class Migration(migrations.Migration):

    initial = True

    dependencies = [
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.CreateModel(
            name='Availability',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('name', models.CharField(choices=[('FT', 'Full-Time'), ('PT', 'Part-Time'), ('IN', 'Internship'), ('PL', 'Placement'), ('GR', 'Graduate')], default='FT', max_length=2, unique=True)),
            ],
        ),
        migrations.CreateModel(
            name='Company',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('name', models.CharField(max_length=100)),
                ('description', models.TextField(max_length=10000)),
                ('access_token', models.CharField(default=hiring.models.company.generate_access_token, max_length=100)),
            ],
        ),
        migrations.CreateModel(
            name='Education',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('level', models.PositiveSmallIntegerField(choices=[(1, 'GCSE'), (2, 'A-level'), (3, 'Foundation Degree'), (4, "Bachelor's Degree"), (5, "Master's Degree"), (6, 'Doctoral Degree')], default=1, unique=True)),
            ],
        ),
        migrations.CreateModel(
            name='Location',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('code', models.PositiveSmallIntegerField(choices=[(1, 'Remote'), (2, 'Birmingham'), (3, 'Bristol'), (4, 'Cambridge'), (5, 'Edinburgh'), (6, 'Glasgow'), (7, 'Leeds'), (8, 'London'), (9, 'Manchester'), (10, 'Newcastle'), (11, 'Oxford'), (12, 'Sheffield')], default=1, unique=True)),
            ],
        ),
        migrations.CreateModel(
            name='Sector',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('name', models.CharField(choices=[('ED', 'Education'), ('FI', 'Finance'), ('GO', 'Government'), ('HE', 'Healthcare'), ('HR', 'Human Resources'), ('LE', 'Legal & Compliance'), ('MA', 'Manufacturing'), ('RE', 'Retail'), ('TE', 'Technology'), ('OT', 'Other')], default='OT', max_length=2, unique=True)),
            ],
        ),
        migrations.CreateModel(
            name='AdminActivityLog',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('action_type', models.CharField(choices=[('DELETE', 'Delete'), ('EDIT', 'Edit'), ('DEACTIVATE', 'Deactivate'), ('ACTIVATE', 'Activate')], max_length=10)),
                ('object_repr', models.CharField(max_length=255)),
                ('timestamp', models.DateTimeField(default=django.utils.timezone.now)),
                ('admin_user', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, to=settings.AUTH_USER_MODEL)),
            ],
        ),
        migrations.CreateModel(
            name='Conversation',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('participants', models.ManyToManyField(related_name='conversations', to=settings.AUTH_USER_MODEL)),
            ],
        ),
        migrations.CreateModel(
            name='JobPosting',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('title', models.CharField(max_length=50, validators=[django.core.validators.MinLengthValidator(4)])),
                ('description', models.TextField(max_length=5000)),
                ('salary', models.PositiveIntegerField()),
                ('application_is_open', models.BooleanField(default=True)),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('updated_at', models.DateTimeField(auto_now=True)),
                ('availabilities', models.ManyToManyField(blank=True, to='hiring.availability')),
                ('company', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, to='hiring.company')),
                ('created_by', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, to=settings.AUTH_USER_MODEL)),
                ('desired_criteria', models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name='jobs_wanted', to='hiring.education')),
                ('minimum_criteria', models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name='jobs_available', to='hiring.education')),
                ('location', models.ForeignKey(null=True, on_delete=django.db.models.deletion.SET_NULL, to='hiring.location')),
                ('sector', models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, to='hiring.sector')),
            ],
        ),
        migrations.CreateModel(
            name='Jobseeker',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('profile_picture', models.ImageField(blank=True, null=True, upload_to='profile_pics/', verbose_name='Profile Picture')),
                ('highschool_name', models.CharField(blank=True, max_length=255, null=True, verbose_name='HighSchool Name')),
                ('highschool_start_date', models.DateField(blank=True, null=True, verbose_name='HighSchool Start Date')),
                ('highschool_end_date', models.DateField(blank=True, null=True, verbose_name='HighSchool End Date')),
                ('highschool_grades', models.TextField(blank=True, max_length=255)),
                ('university_name', models.CharField(blank=True, max_length=255, null=True, verbose_name='University/College Name')),
                ('university_degree', models.CharField(blank=True, max_length=255, null=True, verbose_name='University/College Degree')),
                ('university_start_date', models.DateField(blank=True, null=True, verbose_name='University Start Date')),
                ('university_end_date', models.DateField(blank=True, null=True, verbose_name='University End Date or Expected End Date')),
                ('university_grade', models.CharField(blank=True, max_length=100, null=True, verbose_name='Grade Achieved/Expected')),
                ('experience', models.TextField(blank=True)),
                ('skills', models.TextField(blank=True, null=True)),
                ('aditional_information', models.TextField(blank=True)),
                ('cv_file', models.FileField(blank=True, null=True, upload_to='cv_files/', validators=[django.core.validators.FileExtensionValidator(allowed_extensions=['pdf'])], verbose_name='CV File')),
                ('parsed_cv_data', models.TextField(blank=True, null=True)),
                ('availabilities', models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, to='hiring.availability')),
                ('highest_education_achieved', models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, to='hiring.education', verbose_name='Highest Education Achieved')),
                ('user', models.OneToOneField(on_delete=django.db.models.deletion.CASCADE, to=settings.AUTH_USER_MODEL)),
                ('location', models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, to='hiring.location')),
                ('sector', models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, to='hiring.sector', verbose_name='Preferred Sector')),
            ],
            options={
                'verbose_name': 'Jobseeker',
                'verbose_name_plural': 'Jobseekers',
            },
        ),
        migrations.CreateModel(
            name='Employer',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('profile_picture', models.ImageField(blank=True, null=True, upload_to='profile_pics/', verbose_name='Profile Picture')),
                ('about', models.TextField(max_length=500)),
                ('is_manager', models.BooleanField(default=False)),
                ('company_name', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, to='hiring.company')),
                ('user', models.OneToOneField(on_delete=django.db.models.deletion.CASCADE, to=settings.AUTH_USER_MODEL)),
                ('saved_jobseekers', models.ManyToManyField(blank=True, related_name='saved_by_employers', to='hiring.jobseeker')),
            ],
            options={
                'verbose_name': 'Employer',
                'verbose_name_plural': 'Employers',
            },
        ),
        migrations.CreateModel(
            name='Message',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('content', models.TextField()),
                ('timestamp', models.DateTimeField(auto_now_add=True)),
                ('conversation', models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.CASCADE, related_name='messages', to='hiring.conversation')),
                ('receiver', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='received_messages', to=settings.AUTH_USER_MODEL)),
                ('sender', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='sent_messages', to=settings.AUTH_USER_MODEL)),
            ],
            options={
                'ordering': ['-timestamp'],
            },
        ),
        migrations.CreateModel(
            name='Notification',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('type', models.TextField()),
                ('is_read', models.BooleanField(default=False)),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('job', models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.CASCADE, to='hiring.jobposting')),
                ('recipient', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, to=settings.AUTH_USER_MODEL)),
            ],
        ),
        migrations.CreateModel(
            name='Profile',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('email_verified', models.BooleanField(default=False)),
                ('user', models.OneToOneField(on_delete=django.db.models.deletion.CASCADE, to=settings.AUTH_USER_MODEL)),
            ],
        ),
        migrations.CreateModel(
            name='Favourite',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('saved_on', models.DateTimeField(auto_now_add=True)),
                ('job_posting', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, to='hiring.jobposting')),
                ('job_seeker', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, to='hiring.jobseeker')),
            ],
            options={
                'unique_together': {('job_seeker', 'job_posting')},
            },
        ),
        migrations.CreateModel(
            name='Application',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('status', models.CharField(choices=[('AP', 'Applied'), ('UR', 'Under Review'), ('IN', 'Interview Scheduled'), ('OF', 'Offered'), ('RJ', 'Rejected')], default='AP', max_length=2)),
                ('applied_at', models.DateTimeField(auto_now_add=True)),
                ('updated_at', models.DateTimeField(auto_now=True)),
                ('interview_date', models.DateField(blank=True, null=True, verbose_name='Interview Date')),
                ('interview_time', models.TimeField(blank=True, null=True, verbose_name='Interview Time')),
                ('interview_location', models.CharField(blank=True, max_length=255, null=True, verbose_name='Interview Location')),
                ('interview_link', models.URLField(blank=True, null=True, verbose_name='Interview Link')),
                ('job_posting', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, to='hiring.jobposting')),
                ('jobseeker', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, to='hiring.jobseeker')),
            ],
            options={
                'unique_together': {('jobseeker', 'job_posting')},
            },
        ),
        migrations.CreateModel(
            name='Rating',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('value', models.PositiveSmallIntegerField(validators=[django.core.validators.MaxValueValidator(5)])),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('updated_at', models.DateTimeField(auto_now=True)),
                ('company', models.ForeignKey(editable=False, on_delete=django.db.models.deletion.CASCADE, related_name='company_ratings', to='hiring.company')),
                ('jobseeker', models.ForeignKey(editable=False, on_delete=django.db.models.deletion.CASCADE, related_name='jobseeker_ratings', to='hiring.jobseeker')),
            ],
            options={
                'ordering': ['-created_at'],
                'unique_together': {('jobseeker', 'company')},
            },
        ),
    ]
