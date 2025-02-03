from django.contrib import admin
from django.urls import path
from django.contrib.auth import views as auth_views
from hiring import views
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', views.landing, name='landing'),
    path('account_type/', views.account_type, name='account_type'),
    path('employer_signup/', views.employer_signup, name='employer_signup'),
    path('jobseeker_signup/', views.jobseeker_signup, name='jobseeker_signup'),
    path('login/', auth_views.LoginView.as_view(template_name='login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(next_page='landing'), name='logout'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('edit_profile/', views.edit_profile, name='edit_profile'),
    path('upload_cv/', views.upload_cv, name='upload_cv'),
    path('download_cv/', views.download_cv, name='download_cv'),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)