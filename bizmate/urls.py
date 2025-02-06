"""
URL configuration for bizmate project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.1/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path
from django.contrib.auth import views as auth_views
from hiring import views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', views.landing, name='landing'),
    path('signup/', views.signup, name='signup'),
    path('login/', auth_views.LoginView.as_view(template_name='login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(next_page='landing'), name='logout'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('jobs/', views.JobsView.as_view(), name='jobs'),
    path('job/<int:job_id>/', views.job_applicants, name='applicants'),
    path('employer/saved/', views.saved_jobseekers, name='saved_jobseekers'),
    path('employer/save/<int:jobseeker_id>/', views.save_jobseeker, name='save_jobseeker'),
    path('employer/unsave/<int:jobseeker_id>/', views.unsave_jobseeker, name='unsave_jobseeker'),
]
