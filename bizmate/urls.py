from django.contrib import admin
from django.urls import path
from django.contrib.auth import views as auth_views
from hiring import views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', views.landing, name='landing'),
    path('account_type/', views.account_type, name='account_type'),
    path('employer_signup/', views.employer_signup, name='employer_signup'),
    path('jobseeker_signup/', views.jobseeker_signup, name='jobseeker_signup'),
    path('login/', auth_views.LoginView.as_view(template_name='login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(next_page='landing'), name='logout'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('notifications/', views.notifications, name='notifications'),
    path('notifications/mark_read/<int:notification_id>/', views.change_notification_to_read, name='change_notification_to_read'),
    path('search_jobseeker/', views.search_jobseeker, name='search_jobseeker'),
    path('send_invite/<int:jobseeker_id>/', views.send_invite, name='send_invite'),
]
