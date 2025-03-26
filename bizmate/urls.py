from django.contrib import admin
from django.urls import path, include, reverse_lazy
from django.contrib.auth import views as auth_views
from hiring import views
from django.conf import settings
from django.conf.urls.static import static
from hiring.views import (
    available_slots,
    schedule,
    interview_confirmation,
    resume_feedback,
    jobseeker_stats_dashboard
)

from hiring.views import PasswordResetConfirmViewWithMessage
urlpatterns = [
    path('admin/', admin.site.urls),
    path('admin_dashboard/', views.AdminDashboard.as_view(), name='admin_dashboard'),
    path('activity_log/', views.ActivityLogView.as_view(), name='activity_log'),
    path('admins/', views.AdminListView.as_view(), name='admin_list'),
    path('admins/create_admin/', views.AdminCreateView.as_view(), name='create_admin'),
    path('delete/<str:model>/<int:id>', views.DeleteInstanceView.as_view(), name='delete'),
    path('toggle_active/<int:user_id>/<str:choice>', views.ToggleActiveView.as_view(), name='toggle_active'),

    path('', views.LandingView.as_view(), name='landing'),
    path('hire/', views.HireView.as_view(), name='hire'),

    path('company/register', views.RegisterCompanyView.as_view(), name='register_company'),
    path('employer/register', views.RegisterEmployerView.as_view(), name='register_employer'),
    path('jobseeker/register', views.RegisterJobseekerView.as_view(), name='register_jobseeker'),

    path('sign_in/', auth_views.LoginView.as_view(template_name='sign_in.html'), name='sign_in'),
    path('sign_out/', auth_views.LogoutView.as_view(next_page='landing'), name='sign_out'),

    path('home/', views.home, name='home'),
    path('profile/', views.ProfileFormView.as_view(), name='profile'),
    path('profile/change_password/', auth_views.PasswordChangeView.as_view(template_name='change_password.html', success_url='/profile/'), name='change_password'),
    path('download_cv/', views.download_cv, name='download_cv'),

    path('create_job/', views.JobCreateView.as_view(), name='create_job'),
    path('job_postings/', views.JobPostingListView.as_view(), name='job_postings'),
    path('jobs/<int:pk>/', views.JobPostingDetailView.as_view(), name='job_detail'),
    path('job/<int:pk>/update/', views.JobUpdateView.as_view(), name='edit_job'),
    path('job/<int:pk>/delete/', views.JobDeleteView.as_view(), name='delete_job'),

    path('list_employer_jobs/', views.EmployerJobPostingListView.as_view(), name='list_employer_jobs'),

    path('invite/<int:jobseeker_id>/', views.InviteJobView.as_view(), name='invite_job'),
    path('send_invite/<int:jobseeker_id>/<int:job_id>/', views.SendJobInviteView.as_view(), name='send_job_invite'),

    path('employer/save/<int:jobseeker_id>/', views.SaveJobseekerView.as_view(), name='save_jobseeker'),
    path('employer/unsave/<int:jobseeker_id>/', views.UnsaveJobseekerView.as_view(), name='unsave_jobseeker'),
    path('employer/saved/', views.SavedJobseekerListView.as_view(), name='saved_jobseekers'),

    path('applications/', views.ApplicationsView.as_view(), name='applications'),

    path('notifications/', views.NotificationListView.as_view(), name='notifications'),
    path('notifications/mark_read/<int:notification_id>/', views.ReadNotificationView.as_view(), name='change_notification_to_read'),

    path('jobs/<int:job_id>/add_to_favourites/', views.AddToFavouriteView.as_view(), name='add_to_favourites'),
    path('jobs/<int:job_id>/remove_from_favourites/', views.RemoveFromFavouriteView.as_view(), name='remove_from_favourites'),
    path('favourites/', views.FavouriteJobPostingListView.as_view(), name='view_favourites'),

    path('jobs/<int:job_id>/apply/', views.apply_for_job, name='apply_for_job'),
    path('view_applicants/', views.view_applicants, name='view_applicants'),
    path("application/<int:pk>/", views.ApplicationDetailView.as_view(), name="view_application"),
    path("application/<int:application_id>/reject/", views.RejectApplicationView.as_view(), name="reject_application"),
    path("application/<int:application_id>/schedule_interview/", views.schedule_interview, name="schedule_interview"),
    path("application/<int:application_id>/accept/", views.AcceptApplicationView.as_view(), name="accept_application"),

    path('search_jobseeker/', views.SearchJobseekerView.as_view(), name='search_jobseeker'),
    path('jobseeker/<int:pk>/', views.JobseekerDetailView.as_view(), name='jobseeker_details'),

    path('employers/', views.EmployerListView.as_view(), name='employer_list'),
    path('remove_employer/<int:employer_id>/', views.RemoveEmployerView.as_view(), name='remove_employer'),
    path('employer/<int:pk>/', views.EmployerDetailView.as_view(), name='employer_detail'),

    path('companies/', views.CompanyListView.as_view(), name='company_list'),
    path('company/<int:pk>/', views.CompanyDetailView.as_view(), name='company_detail'),

    path('rate/<int:company_id>/', views.RatingFormView.as_view(), name='rate_company'),
    path('rating/<int:pk>/view/', views.RatingDetailView.as_view(), name='rating_view'),
    path('rating/list/', views.RatingListView.as_view(), name='list_rating'),
    path('company_rating/', views.CompanyRatingListView.as_view(), name='list_company_rating'),
    path('jobseeker_rating/', views.JobseekerRatingListView.as_view(), name='list_jobseeker_rating'),
    path('rating/<int:pk>/delete/', views.DeleteRatingView.as_view(), name='delete_rating'),

    path('messages/', views.MessageListView.as_view(), name='message_list'),
    path('messages/<int:user_id>/', views.ConversationDetailView.as_view(), name='message_detail'),
    path('messages/send/<int:user_id>/', views.SendMessageView.as_view(), name='send_message'),
    path('messages/start/', views.StartConversationView.as_view(), name='start_conversation'),

    path('chatbot/', views.ChatbotView.as_view(), name='chatbot'),

    path('', include('pwa.urls')),

    path('verify-email/<uidb64>/<token>/', views.verify_email, name='verify_email'),

    path('password_reset/', auth_views.PasswordResetView.as_view(
        template_name='registration/password_reset.html'), name='password_reset'),

    path('password_reset_done/', auth_views.PasswordResetDoneView.as_view(
        template_name='registration/password_reset_done.html'), name='password_reset_done'),

    path('reset/<uidb64>/<token>/', PasswordResetConfirmViewWithMessage.as_view(
        template_name='registration/password_reset_confirm.html', success_url=reverse_lazy('sign_in')),
        name='password_reset_confirm'),

    path('reset/done/', auth_views.PasswordResetCompleteView.as_view(
        template_name='registration/password_reset_complete.html',  extra_context={'login_url': 'sign_in'}),
        name='password_reset_complete'),

    path('delete_account/', views.DeleteAccountView.as_view(), name='delete_account'),

    path('employer/<int:employer_id>/available_slots/', available_slots, name='available_slots'),

    path('schedule/<int:application_id>/', schedule, name='schedule'),

    path('interview_confirmation/<int:interview_id>/', interview_confirmation, name='interview_confirmation'),

    path('resume-feedback/', resume_feedback, name='resume_feedback'),

    path('profile_status/', views.jobseeker_profile_status, name='profile_status'),

    path('statistics/', jobseeker_stats_dashboard, name='statistics'),

]

urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
