from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from patient.models import Patient
from appointment.models import Appointment

@login_required
def dashboard_nurse(request):
    # Fetch key metrics for the nurse dashboard
    total_patients = Patient.objects.count()
    active_appointments = Appointment.objects.filter(status='scheduled').count()
    
    # Query latest registered patients to record vitals
    patients_list = Patient.objects.all().order_by('-id')[:6]
    
    context = {
        'total_patients': total_patients,
        'active_appointments': active_appointments,
        'patients_list': patients_list,
    }
    return render(request, 'dashboard_nurse/dashboard_nurse.html', context)


@login_required
def nurse_update_patient(request, id):
    """Nurse-specific view: record patient vitals (weight, height, temperature, tension, age)."""
    from django import forms as django_forms

    patient = get_object_or_404(Patient, pk=id)

    class NurseVitalsForm(django_forms.ModelForm):
        class Meta:
            model = Patient
            fields = ['weight', 'height', 'temperature', 'tension', 'age']
            widgets = {
                'weight': django_forms.NumberInput(attrs={'step': '0.01', 'placeholder': 'kg'}),
                'height': django_forms.NumberInput(attrs={'step': '0.01', 'placeholder': 'cm'}),
                'temperature': django_forms.NumberInput(attrs={'step': '0.1', 'placeholder': '°C'}),
                'tension': django_forms.NumberInput(attrs={'placeholder': 'mmHg'}),
                'age': django_forms.NumberInput(attrs={'placeholder': 'years'}),
            }

    if request.method == 'POST':
        form = NurseVitalsForm(request.POST, instance=patient)
        if form.is_valid():
            form.save()
            messages.success(request, f"Vitals for {patient.name} recorded successfully!")
            return redirect('dashboard_nurse')
    else:
        form = NurseVitalsForm(instance=patient)

    context = {
        'form': form,
        'patient': patient,
    }
    return render(request, 'dashboard_nurse/update_patient_vitals.html', context)
