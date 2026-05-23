from django.contrib import admin
from django.urls import include, path
from applications import views

urlpatterns = [
    path('', views.home, name='home'),
    path('admin/', admin.site.urls),
    path('', include('applications.urls')),
]
