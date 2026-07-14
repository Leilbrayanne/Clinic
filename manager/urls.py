from django.urls import path, include
from . import views
from manager.views import manager_generate_user_report

urlpatterns = [
    # Manager Dashboard Home
    path('dashboard/', views.dashboard_manager, name='dashboard_manager'),
    path('manager_generate_user_report/', manager_generate_user_report, name='manager_generate_user_report'),
    
    # Cashier Management
    path('cashier/', views.cashier_view, name='cashier_view'),
    path('cashier/update/<int:id>/', views.update_cashier, name='update_cashier'),
    path('cashier/details/<int:id>/', views.cashier_details, name='details_cashier'),
    path('cashier/search/', views.search_cashier, name='search_cashier'),

    # Doctor Management
    path('doctor/', views.doctor_view, name='doctor_view'),
    path('doctor/update/<int:id>/', views.update_doctor, name='update_doctor'),
    path('doctor/details/<int:id>/', views.doctor_details, name='details_doctor'),
    path('doctor/search/', views.search_doctor, name='search_doctor'),

    # Nurse Management
    path('nurse/', views.nurse_view, name='nurse_view'),
    path('nurse/update/<int:id>/', views.update_nurse, name='update_nurse'),
    path('nurse/details/<int:id>/', views.nurse_details, name='details_nurse'),
    path('nurse/search/', views.search_nurse, name='search_nurse'),
]
