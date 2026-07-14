from django.urls import path
from . import views


urlpatterns = [
    path('', views.dashboard_cashier, name='dashboard_cashier'),
    path('pat1/', views.cashier_patient_view, name='cashier_patient_view'),
    path('search/', views.cashier_search_patient, name='cashier_search_patient'),
    path('update/<int:id>/', views.cashier_update_patient, name='cashier_update_patient'),
    path('details/<int:id>/', views.cashier_patient_details, name='cashier_patient_details'),
    path('report/', views.cashier_generate_patient_report, name='cashier_generate_patient_report'),
]
