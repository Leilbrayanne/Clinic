from django.urls import path
from . import views

urlpatterns = [

    path('', views.dashboard_doctor, name='dashboard_doctor'),

    # Patient-related URLs for doctors
    path('pat3/', views.doctor_patient_view, name='doctor_patient_view'),
    path('search_patient/', views.doctor_search_patient, name='doctor_search_patient'),
    path('update_patient/<int:id>/', views.doctor_update_patient, name='doctor_update_patient'),
    path('pat3/update/<int:id>/', views.doctor_update_patient, name='doctor_update_patient_pat3'),
    path('details_patient/<int:id>/', views.doctor_patient_details, name='doctor_patient_details'),
    # pat3/details alias (used by cashier-cross-links)
    path('pat3/details/<int:id>/', views.doctor_patient_details, name='doctor_patient_details_pat3'),

    # Appointment-related URLs for doctors
    path('appointment/', views.appointment_list, name='appointment_list'),

    path('appointments/', views.appointment_view, name='appointment_view'),

    # Update an appointment's details
    path('appointments/update/<int:id>/', views.update_appointment, name='update_appointment'),

    # List of appointments with search and pagination (alternative list view)
    path('appointments/list/', views.appointment_list, name='c_appointment_list'),

    # Search for an appointment
    path('appointments/search/', views.search_appointment, name='search_appointment'),

    path('appointments/details/<int:id>/', views.appointment_details, name='appointment_details'),
    path('report/', views.generate_appointment_report, name='generate_appointment_report'),
]
