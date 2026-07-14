from django.urls import path
from . import views

urlpatterns = [
    path('', views.dashboard_nurse, name='dashboard_nurse'),
    path('update_patient/<int:id>/', views.nurse_update_patient, name='nurse_update_patient'),
]
