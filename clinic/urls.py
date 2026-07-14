"""
URL configuration for clinic project.
"""
from django.contrib import admin
from django.urls import path, include
from django.views.generic import RedirectView
from .views import home
from manager.views import manager_generate_user_report

urlpatterns = [
    # Admin
    path('admin/', admin.site.urls),

    # Root → redirect to login
    path('', RedirectView.as_view(url='/user/login/', permanent=False)),

    # Auth
    path('user/', include('user.urls')),

    # Public
    path('home/', home, name='home'),

    # Role dashboards
    path('patient/', include('patient.urls')),
    path('dashboard_cashier/', include('cashier.urls')),
    path('dashboard_nurse/', include('nurse.urls')),
    path('dashboard_doctor/', include('doctor.urls')),
    path('dashboard_manager/', include('manager.urls')),

    # Contact / misc
    path('contactrequest/', include('contactrequest.urls')),

    # i18n language switch
    path('i18n/', include('django.conf.urls.i18n')),
]
