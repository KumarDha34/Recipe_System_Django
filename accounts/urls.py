from django.urls import path
from .import views


urlpatterns = [
    path('',views.landing,name='landing'),
    path('signup/',views.signup_view,name='signup'),
    path('login/',views.login_view,name='login'),
    path('logout/',views.logout_view,name='logout'),

    # Admin User Management
    path("admin-dashboard/users/",views.user_list,name="user_list"),
    path("admin-dashboard/users/approve/<int:user_id>/",views.approve_contributor,name="approve_contributor"),
    path("admin-dashboard/users/reject/<int:user_id>/",views.reject_contributor,name="reject_contributor"),
    path("admin-dashboard/users/delete/<int:user_id>/",views.delete_user,name="delete_user"),
]
