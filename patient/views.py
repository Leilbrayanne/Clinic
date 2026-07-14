from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from appointment.models import Appointment

@login_required
def dashboard_patient(request):
    # Fetch the patient's appointments if they are linked to a patient profile
    appointments = []
    patient_profile = None
    
    if hasattr(request.user, 'patient') and request.user.patient:
        patient_profile = request.user.patient
        appointments = Appointment.objects.filter(patient=patient_profile).order_by('-date')
        
    context = {
        'patient_profile': patient_profile,
        'appointments': appointments,
    }
    return render(request, 'dashboard_patient/dashboard_patient.html', context)
