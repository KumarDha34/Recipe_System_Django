from django.urls import path
from . import views

urlpatterns = [
    path('admin-dashboard/', views.admin_dashboard, name='admin_dashboard'),
    path('contributor-dashboard/', views.contributor_dashboard, name='contributor_dashboard'),
    path('user-dashboard/', views.user_dashboard, name='user_dashboard'),

    path('admin-dashboard/settings/', views.admin_settings, name='admin_settings'),

]
