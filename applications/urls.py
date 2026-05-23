from django.urls import path
from . import views

app_name = 'applications'

urlpatterns = [
    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('applications/', views.application_list, name='list'),
    path('applications/create/', views.application_create, name='create'),
    path('applications/<int:application_id>/review/', views.review_create, name='review_create'),
    path('panel/', views.admin_panel, name='admin_panel'),
    path('panel/applications/<int:application_id>/status/', views.admin_application_update, name='admin_status_update'),
]
