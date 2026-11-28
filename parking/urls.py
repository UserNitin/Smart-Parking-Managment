"""URL routes for the parking app."""

from django.urls import path

from . import views

urlpatterns = [
    path('', views.home_view, name='home'),
    path('login/', views.login_view, name='login'),
    path('signup/', views.signup_view, name='signup'),
    path('logout/', views.logout_view, name='logout'),
    path('map/', views.parking_map, name='parking_map'),
    path('attendant/', views.attendant_dashboard, name='attendant_dashboard'),
    path('manager/', views.manager_dashboard, name='manager_dashboard'),
    path('entry/', views.vehicle_entry, name='vehicle_entry'),
    path('exit/', views.vehicle_exit, name='vehicle_exit'),
    path('slots/', views.slot_list, name='slot_list'),
]
