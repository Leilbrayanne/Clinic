from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.core.paginator import Paginator
from django.contrib.auth.decorators import login_required
from django.urls import reverse
from django.db.models import Q
from django.utils import timezone
from datetime import date
import json

from patient.models import Patient, Prescription, AuditLog
from patient.forms import PatientForm
from appointment.models import Appointment
from appointment.forms import AppointmentForm
from .models import DoctorProfile
from .forms import DoctorForm


@login_required
def dashboard_doctor(request):
    doctor = getattr(request.user, 'doctor_profile', None)
    if not doctor:
        messages.error(request, "Access denied. You do not have an approved Doctor profile on this system.")
        from user.views import redirect_role_dashboard
        return redirect_role_dashboard(request.user)

    today = date.today()

    todays_appointments = Appointment.objects.filter(
        doctor=doctor,
        date=today,
        status='scheduled'
    ).order_by('start_time')

    upcoming_appointments = Appointment.objects.filter(
        doctor=doctor,
        date__gt=today,
        status='scheduled'
    ).order_by('date', 'start_time')[:5]

    calendar_appointments = Appointment.objects.filter(doctor=doctor)
    calendar_events = []
    for appt in calendar_appointments:
        calendar_events.append({
            'title': f"{appt.patient.name} - {appt.reason}",
            'start': f"{appt.date}T{appt.start_time.strftime('%H:%M:%S')}",
            'end': f"{appt.date}T{appt.end_time.strftime('%H:%M:%S')}",
            'backgroundColor': '#0d9488' if appt.status == 'scheduled' else '#10b981' if appt.status == 'completed' else '#ef4444',
            'borderColor': '#0d9488' if appt.status == 'scheduled' else '#10b981' if appt.status == 'completed' else '#ef4444',
            'url': f"/dashboard_doctor/appointments/details/{appt.id}/"
        })
    calendar_events_json = json.dumps(calendar_events)

    context = {
        'doctor': doctor,
        'todays_appointments': todays_appointments,
        'upcoming_appointments': upcoming_appointments,
        'calendar_events_json': calendar_events_json,
    }
    return render(request, 'dashboard_doctor/dashboard_doctor.html', context)


@login_required
def patient_list(request):
    doctor = getattr(request.user, 'doctor_profile', None)
    if not doctor:
        messages.error(request, "Access denied. You do not have an approved Doctor profile on this system.")
        from user.views import redirect_role_dashboard
        return redirect_role_dashboard(request.user)

    patients = Patient.objects.filter(
        appointment__doctor=doctor
    ).distinct()
    context = {'patients': patients}
    return render(request, 'dashboard_doctor/patient/patient_list.html', context)


def doctor_patient_view(request):
    patients = Patient.objects.all().order_by('-created_at')
    search_query = request.GET.get('search', '')

    if search_query:
        patients = patients.filter(name__icontains=search_query)

    paginator = Paginator(patients, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    form = PatientForm()

    if request.method == "POST":
        if "addpatient" in request.POST:
            form = PatientForm(request.POST)
            if form.is_valid():
                form.save()
                messages.success(request, "Patient added successfully!")
                return redirect('doctor_patient_view')

        elif "deletepatient" in request.POST:
            patient_id = request.POST.get("del_patient")
            if patient_id:
                patient = get_object_or_404(Patient, pk=patient_id)
                patient.delete()
                messages.success(request, "Patient deleted successfully!")
                return redirect(reverse('doctor_patient_view') + f'?search={search_query}')

    context = {
        'patients': patients,
        'form': form,
        'search_query': search_query,
    }
    return render(request, 'dashboard_doctor/patient/patient.html', context)


def doctor_update_patient(request, id):
    patient_instance = get_object_or_404(Patient, pk=id)
    form = PatientForm(instance=patient_instance)

    if request.method == "POST":
        form = PatientForm(request.POST, instance=patient_instance)
        if form.is_valid():
            form.save()
            messages.success(request, "Patient updated successfully!")
            return redirect('doctor_patient_view')

    context = {
        'form': form,
        'patient_instance': patient_instance,
    }
    return render(request, "dashboard_doctor/patient/update_patient.html", context)


@login_required
def doctor_patient_details(request, id):
    patient = get_object_or_404(Patient, pk=id)

    if request.method == "POST" and "add_prescription" in request.POST:
        meds = request.POST.get('medications')
        inst = request.POST.get('instructions', '')
        if meds:
            presc = Prescription.objects.create(
                patient=patient,
                doctor_name=f"Dr. {request.user.username.capitalize()}",
                medications=meds,
                instructions=inst
            )
            AuditLog.objects.create(
                user=request.user,
                username=request.user.username,
                role="Doctor",
                action=f"Created E-Prescription: {presc.barcode_id}",
                patient_name=patient.name,
                ip_address=request.META.get('REMOTE_ADDR')
            )
            messages.success(request, f"E-Prescription {presc.barcode_id} created successfully!")
            return redirect('doctor_patient_details', id=patient.id)

    AuditLog.objects.create(
        user=request.user,
        username=request.user.username,
        role="Doctor",
        action="Viewed Patient Medical Profile & Vitals",
        patient_name=patient.name,
        ip_address=request.META.get('REMOTE_ADDR')
    )

    prescriptions = patient.prescriptions.all().order_by('-created_at')

    context = {
        'patient': patient,
        'prescriptions': prescriptions,
    }
    return render(request, 'dashboard_doctor/patient/patient_details_template.html', context)


def doctor_search_patient(request):
    if request.method == 'POST':
        q = request.POST.get('q')
    else:
        q = request.GET.get('q')

    if q:
        patients = Patient.objects.filter(name__icontains=q)
    else:
        patients = Patient.objects.none()

    context = {'patients': patients}
    return render(request, 'dashboard_doctor/patient/patient_list.html', context)


def appointment_view(request):
    search_query = request.GET.get('search', '')
    appointments = Appointment.objects.all().order_by('-created_at')

    if search_query:
        appointments = appointments.filter(
            Q(patient__name__icontains=search_query) |
            Q(reason__icontains=search_query)
        )

    paginator = Paginator(appointments, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    form = AppointmentForm()

    if request.method == "POST":
        if "addappointment" in request.POST:
            form = AppointmentForm(request.POST)
            if form.is_valid():
                form.save()
                messages.success(request, "Appointment added successfully!")
                return redirect('appointment_view')

        elif "deleteappointment" in request.POST:
            appointment_id = request.POST.get("del_appointment")
            if appointment_id:
                appointment = get_object_or_404(Appointment, pk=appointment_id)
                appointment.delete()
                messages.success(request, "Appointment deleted successfully!")
                return redirect('appointment_view')

    context = {
        'appointments': page_obj,
        'form': form,
        'search_query': search_query,
    }
    return render(request, 'dashboard_doctor/appointment/appointment.html', context)


def update_appointment(request, id):
    appointment_instance = get_object_or_404(Appointment, pk=id)

    if request.method == "POST":
        form = AppointmentForm(request.POST, instance=appointment_instance)
        if form.is_valid():
            form.save()
            messages.success(request, "Appointment updated successfully!")
            return redirect('appointment_view')
        else:
            messages.error(request, "Please correct the errors below.")
    else:
        form = AppointmentForm(instance=appointment_instance)

    context = {
        'form': form,
        'appointment_instance': appointment_instance
    }
    return render(request, "dashboard_doctor/appointment/update_appointment.html", context)


def appointment_list(request):
    query = request.GET.get('search', '')
    appointments = Appointment.objects.all()

    if query:
        appointments = appointments.filter(
            Q(patient__name__icontains=query) | Q(reason__icontains=query)
        )

    paginator = Paginator(appointments, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    return render(request, 'appointment_list.html', {'appointments': page_obj, 'search_query': query})


def search_appointment(request):
    if request.method == 'POST':
        q = request.POST.get('q')
        appointments = Appointment.objects.filter(
            Q(patient__name__icontains=q) | Q(reason__icontains=q)
        )
        return render(request, 'dashboard_doctor/appointment/appointment_list.html', {'appointments': appointments})


def appointment_details(request, id):
    appointment = get_object_or_404(Appointment, pk=id)
    context = {'appointment': appointment}
    return render(request, 'dashboard_doctor/appointment/appointment_details.html', context)


def generate_appointment_report(request):
    from django.http import HttpResponse
    from datetime import datetime
    from io import BytesIO
    from reportlab.pdfgen import canvas
    from reportlab.lib.pagesizes import letter
    from reportlab.lib.units import inch

    if request.method == 'POST':
        start_date_str = request.POST.get('start_date')
        end_date_str = request.POST.get('end_date')
        search_query = request.POST.get('search', '')
        status_filter = request.POST.get('status_filter', '')

        if not start_date_str or not end_date_str:
            return HttpResponse("Please provide both start and end dates.")

        try:
            start_date = datetime.strptime(start_date_str, '%Y-%m-%d').date()
            end_date = datetime.strptime(end_date_str, '%Y-%m-%d').date()
        except ValueError:
            return HttpResponse("Invalid date format. Please use YYYY-MM-DD.")

        appointments = Appointment.objects.filter(date__range=[start_date, end_date])

        if search_query:
            appointments = appointments.filter(
                Q(patient__name__icontains=search_query) |
                Q(doctor__name__icontains=search_query)
            )

        if status_filter:
            appointments = appointments.filter(status=status_filter)

        buffer = BytesIO()
        p = canvas.Canvas(buffer, pagesize=letter)

        p.setFont("Helvetica-Bold", 16)
        p.drawString(inch, letter[1] - inch, "Appointment Report")

        headers = ['Doctor Name', 'Patient Name', 'Date', 'Start Time', 'End Time', 'Status']
        p.setFont("Helvetica-Bold", 10)
        x = inch
        y = letter[1] - 1.5 * inch
        for header in headers:
            p.drawString(x, y, header)
            x += 1.5 * inch

        p.setFont("Helvetica", 10)
        y -= 0.3 * inch
        for appointment in appointments:
            x = inch
            data = [
                appointment.doctor.name,
                appointment.patient.name,
                appointment.date.strftime('%Y-%m-%d'),
                appointment.start_time.strftime('%H:%M:%S'),
                appointment.end_time.strftime('%H:%M:%S'),
                appointment.status,
            ]
            for item in data:
                p.drawString(x, y, str(item))
                x += 1.5 * inch
            y -= 0.25 * inch
            if y < inch:
                p.showPage()
                p.setFont("Helvetica-Bold", 10)
                x = inch
                y = letter[1] - 1.5 * inch
                for header in headers:
                    p.drawString(x, y, header)
                    x += 1.5 * inch
                p.setFont("Helvetica", 10)
                y -= 0.3 * inch

        p.save()
        buffer.seek(0)

        response = HttpResponse(buffer, content_type='application/pdf')
        response['Content-Disposition'] = 'attachment; filename="appointment_report.pdf"'
        return response
    else:
        return HttpResponse("Invalid request method.")