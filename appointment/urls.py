from django.urls import path
from . import views

urlpatterns = [
    # Main appointment management view
    path('appointments/', views.appointment_view, name='appointment_view'),
    
    # Update an appointment's details
    path('appointments/update/<int:id>/', views.update_appointment, name='update_appointment'),
    
    # List of appointments with search and pagination (alternative list view)
    path('appointments/list/', views.appointment_list, name='appointment_list'),
    
    # Search for an appointment
    path('appointments/search/', views.search_appointment, name='search_appointment'),
    
    # Detailed view of a specific appointment
    path('appointments/details/<int:id>/', views.appointment_details, name='appointment_details'),
    path('report/', views.generate_appointment_report, name='generate_appointment_report')
]