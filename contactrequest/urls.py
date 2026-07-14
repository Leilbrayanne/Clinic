from django.urls import path
from . import views

urlpatterns = [
    path('contact/', views.contact_list, name='contact_list'),
    path('submit_contact_form/', views.submit_contact_form, name='submit_contact_form'),
    path('delete_contact_request/<int:id>/', views.delete_contact_request, name='delete_contact_request'),
    path('requests/', views.doctor_requests, name='contact_requests'),
]
