from django.contrib import admin
from django.urls import path, include, reverse_lazy
from django.contrib.auth import views as auth_views
from hiring import views
from django.conf import settings
from django.conf.urls.static import static
from hiring.views.authentication import verify_email
from hiring.views import CustomPasswordResetConfirmView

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

    path('invite_job_for_jobseeker/<int:jobseeker_id>/', views.invite_job_for_jobseeker, name='invite_job_for_jobseeker'),
    path('send_job_invite/<int:jobseeker_id>/<int:job_id>/', views.send_job_invite, name='send_job_invite'),

    path('create_job/',views.create_job, name='create_job'),
    path('edit_job/<int:job_id>/',views.edit_job, name='edit_job'),
    path('jobs/<int:pk>/', views.JobPostingDetailView.as_view(), name='job_detail'),
    path('job_postings/', views.JobPostingListView.as_view(), name='job_postings'),
    #delete job

    path('jobs/<int:job_id>/add_to_favourites/', views.add_to_favourites, name='add_to_favourites'),
    path('jobs/<int:job_id>/remove_from_favourites/', views.remove_from_favourites, name='remove_from_favourites'),
    path('favourites/', views.FavouriteJobPostingListView.as_view(), name='view_favourites'),

    path('job/<int:job_id>/', views.job_applicants, name='applicants'),
    path('jobs/<int:job_id>/apply/', views.apply_for_job, name='apply_for_job'),
    path('view_applicants/', views.view_applicants, name='view_applicants'),

    path("jobrecommendations/", views.job_recommendations, name="job_recommendations"),
    path("employer_recommendations/", views.employer_recommendations, name="employer_recommendations"),
    path('jobseeker_recommendations/', views.jobseeker_recommendations, name='jobseeker_recommendations'),


    path('search_jobseeker/', views.SearchJobseekerView.as_view(), name='search_jobseeker'),
    path('jobseeker/<int:pk>/', views.JobseekerDetailView.as_view(), name='jobseeker_details'),
    path('delete/<str:model>/<int:id>', views.delete, name='delete'),
    path('toggle_active/<int:user_id>/<str:choice>', views.toggle_active, name='toggle_active'),

    path('employers/', views.EmployerListView.as_view(), name='employer_list'),
    path('employer/<int:pk>/', views.EmployerDetailView.as_view(), name='employer_detail'),

    path('employer/saved/', views.saved_jobseekers, name='saved_jobseekers'),
    path('employer/save/<int:jobseeker_id>/', views.save_jobseeker, name='save_jobseeker'),
    path('employer/unsave/<int:jobseeker_id>/', views.unsave_jobseeker, name='unsave_jobseeker'),
    path('list_employer_jobs/', views.EmployerJobPostingListView.as_view(), name='list_employer_jobs'),

    path('rate/<int:company_id>/', views.RatingFormView.as_view(), name='rate_company'),
    path('rating/<int:pk>/view/', views.RatingDetailView.as_view(), name='rating_view'),
    path('rating/list/', views.RatingListView.as_view(), name='list_rating'),
    path('company_rating/', views.CompanyRatingListView.as_view(), name='list_company_rating'),
    path('jobseeker_rating/', views.JobseekerRatingListView.as_view(), name='list_jobseeker_rating'),
    path('rating/<int:pk>/delete/', views.DeleteRatingView.as_view(), name='delete_rating'),
    path('view_applicants/', views.view_applicants, name='view_applicants'),

    #path('messages/', views.message_list, name='message_list'),  
    #path('messages/<int:user_id>/', views.conversation_detail, name='message_detail'),  
    #path('messages/send/<int:user_id>/', views.send_message, name='send_message'),
    #path('messages/start/', views.start_conversation, name='start_conversation'),
    path('activity_log/', views.activity_log_view, name='activity_log'),

    path('', include('pwa.urls')),

    path('verify-email/<uidb64>/<token>/', verify_email, name='verify_email'),

    path('password_reset/', auth_views.PasswordResetView.as_view(
        template_name='registration/password_reset.html'), name='password_reset'),

    path('password_reset_done/', auth_views.PasswordResetDoneView.as_view(
        template_name='registration/password_reset_done.html'), name='password_reset_done'),

    path('reset/<uidb64>/<token>/', CustomPasswordResetConfirmView.as_view(
        template_name='registration/password_reset_confirm.html', success_url=reverse_lazy('login')), 
        name='password_reset_confirm'),

    path('reset/done/', auth_views.PasswordResetCompleteView.as_view(
        template_name='registration/password_reset_complete.html',  extra_context={'login_url': 'login'}), 
        name='password_reset_complete'),
]

urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
