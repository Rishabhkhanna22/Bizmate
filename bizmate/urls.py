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
from hiring import views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('jobs/<int:job_id>/add_to_favourites/', views.add_to_favourites, name='add_to_favourites'),
    path('jobs/<int:job_id>/remove_from_favourites/', views.remove_from_favourites, name='remove_from_favourites'),
    path('favourites/', views.view_favourites, name='view_favourites'),
    path('jobs/<int:job_id>/apply/', views.apply_for_job, name='apply_for_job'),
    path('jobs/<int:job_id>/', views.job_detail, name='job_detail'),
]