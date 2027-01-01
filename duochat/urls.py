"""
URL configuration for duochat project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.1/topics/http/urls/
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
from django.conf import settings
from django.conf.urls.static import static
from django.shortcuts import redirect
from chat import views

urlpatterns = [
    path('', lambda request: redirect('room', room_name='ourchat')),
    path('admin/', admin.site.urls),
    path('logout/', views.logout_view, name='logout'),
    path('room/<str:room_name>/', views.room_view, name='room'),
    path('api/room/<str:room_name>/upload-voice/', views.upload_voice_note, name='upload_voice'),
    path('login/', views.login_view, name='login'),

] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)