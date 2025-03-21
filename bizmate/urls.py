from django.contrib import admin
from django.urls import path
from django.contrib.auth import views as auth_views
from hiring import views
from django.conf import settings
from django.conf.urls.static import static
from hiring.views import verify_email, leaderboard_view

urlpatterns = [
    path('admin/', admin.site.urls),
    path('admin_dashboard', views.admin_dashboard, name='admin_dashboard'),

    path('', views.landing, name='landing'),
    path('dashboard/', views.dashboard, name='dashboard'),

    path('account_type/', views.account_type, name='account_type'),
    path('employer_signup/', views.employer_signup, name='employer_signup'),
    path('jobseeker_signup/', views.jobseeker_signup, name='jobseeker_signup'),
    path('login/', auth_views.LoginView.as_view(template_name='login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(next_page='landing'), name='logout'),

    path('edit_profile/', views.edit_profile, name='edit_profile'),
    path('download_cv/', views.download_cv, name='download_cv'),

    path('notifications/', views.notifications, name='notifications'),
    path('notifications/mark_read/<int:notification_id>/', views.change_notification_to_read, name='change_notification_to_read'),

    path('send_invite/<int:jobseeker_id>/', views.send_invite, name='send_invite'),

    path('create_job/',views.create_job, name='create_job'),
    path('edit_job/<int:job_id>/',views.edit_job, name='edit_job'),
    path('jobs/<int:job_id>/', views.job_detail, name='job_detail'),
    path('job_postings/', views.JobPostingsView.as_view(), name='job_postings'),

    path('jobs/<int:job_id>/add_to_favourites/', views.add_to_favourites, name='add_to_favourites'),
    path('jobs/<int:job_id>/remove_from_favourites/', views.remove_from_favourites, name='remove_from_favourites'),
    path('favourites/', views.view_favourites, name='view_favourites'),

    path('job/<int:job_id>/', views.job_applicants, name='applicants'),
    path('jobs/<int:job_id>/apply/', views.apply_for_job, name='apply_for_job'),


    path("jobrecommendations/", views.job_recommendations, name="job_recommendations"),
    path("employer_recommendations/", views.employer_recommendations, name="employer_recommendations"),


    path('search_jobseeker/', views.SearchJobseekerView.as_view(), name='search_jobseeker'),
    path('jobseeker/<int:pk>/', views.JobseekerDetailView.as_view(), name='jobseeker_details'),
    path('delete/<str:model>/<int:jobseeker_id>', views.delete, name='delete'),
    path('deactivate/<int:user_id>/', views.deactivate_user, name='deactivate'),

    path('employers/', views.EmployerListView.as_view(), name='employer_list'),
    path('employer/<int:pk>/', views.EmployerDetailView.as_view(), name='employer_detail'),

    path('employer/saved/', views.saved_jobseekers, name='saved_jobseekers'),
    path('employer/save/<int:jobseeker_id>/', views.save_jobseeker, name='save_jobseeker'),
    path('employer/unsave/<int:jobseeker_id>/', views.unsave_jobseeker, name='unsave_jobseeker'),
    path('list_employer_jobs/', views.list_employer_jobs, name='list_employer_jobs'),
    path('send_verification_email/', views.send_verification_email, name='send_verification_email'),
    path('employer/<int:employer_id>/available_slots/', views.available_slots, name='available_slots'),
    path('schedule_interview/<int:jobseeker_id>/<int:slot_id>/', views.schedule_interview, name='schedule_interview'),
    path('interview_confirmation/<int:interview_id>/', views.interview_confirmation, name='interview_confirmation'),
    path('resume-feedback/', views.resume_feedback, name='resume_feedback'),
    path('leaderboard/', leaderboard_view, name='leaderboard'),
    path('statistics/', views.jobseeker_stats_dashboard, name='statistics'),
]

urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
