from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.core.paginator import Paginator
from django.contrib.auth.decorators import login_required
from django import forms
from django.http import HttpResponse
from datetime import datetime
from io import BytesIO
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter
from reportlab.lib.units import inch

from patient.models import Patient, Prescription, AuditLog
from patient.forms import PatientForm
from appointment.models import Appointment


@login_required
def dashboard_cashier(request):
    """Cashier portal landing — real stats from DB."""
    total_patients = Patient.objects.count()
    paid_patients = Patient.objects.exclude(payment__isnull=True).exclude(payment=0).count()
    unpaid_patients = Patient.objects.filter(payment__isnull=True).count() + Patient.objects.filter(payment=0).count()
    pending_prescriptions = Prescription.objects.filter(is_filled=False).count()

    context = {
        'total_patients': total_patients,
        'paid_patients': paid_patients,
        'unpaid_patients': unpaid_patients,
        'pending_prescriptions': pending_prescriptions,
    }
    return render(request, 'dashboard_cashier/dashboard_cashier.html', context)



def cashier_patient_view(request):
    search_query = request.GET.get('search', '')
    patients = Patient.objects.all().order_by('-created_at')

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
                return redirect('cashier_patient_view')

        elif "deletepatient" in request.POST:
            patient_id = request.POST.get("del_patient")
            if patient_id:
                patient = get_object_or_404(Patient, pk=patient_id)
                patient.delete()
                messages.success(request, "Patient deleted successfully!")
                return redirect('cashier_patient_view')

    context = {
        'patients': page_obj,
        'form': form,
        'search_query': search_query,
    }
    return render(request, 'dashboard_cashier/patient/patient.html', context)


def cashier_search_patient(request):
    if request.method == 'POST':
        q = request.POST.get('q')
        if q:
            patients = Patient.objects.filter(name__icontains=q)
            return render(request, 'dashboard_cashier/patient/patient_list.html', {'patients': patients})
    return render(request, 'dashboard_cashier/patient/patient_list.html')


@login_required
def cashier_update_patient(request, id):
    patient = get_object_or_404(Patient, pk=id)

    if request.method == "POST" and "fill_prescription" in request.POST:
        presc_id = request.POST.get('prescription_id')
        if presc_id:
            presc = get_object_or_404(Prescription, id=presc_id)
            presc.is_filled = True
            presc.save()
            AuditLog.objects.create(
                user=request.user,
                username=request.user.username,
                role="Cashier/Pharmacist",
                action=f"Filled Prescription: {presc.barcode_id}",
                patient_name=patient.name,
                ip_address=request.META.get('REMOTE_ADDR')
            )
            messages.success(request, f"E-Prescription {presc.barcode_id} filled and checked out successfully!")
            return redirect('cashier_update_patient', id=patient.id)

    if request.user.has_perm('patient.change_doctorfields'):
        form = PatientForm(request.POST or None, instance=patient)
    elif request.user.has_perm('patient.change_nursefields'):
        class NursePatientForm(forms.ModelForm):
            class Meta:
                model = Patient
                fields = ['weight', 'height', 'temperature', 'tension', 'age']
        form = NursePatientForm(request.POST or None, instance=patient)
    else:
        class CashierPatientForm(forms.ModelForm):
            class Meta:
                model = Patient
                fields = ['name', 'phone', 'email', 'address', 'gender', 'date_of_birth', 'reason', 'payment']
        form = CashierPatientForm(request.POST or None, instance=patient)

    if request.method == "POST" and "fill_prescription" not in request.POST:
        if form.is_valid():
            form.save()
            messages.success(request, "Patient updated successfully!")
            return redirect('cashier_patient_view')

    prescriptions = patient.prescriptions.all().order_by('-created_at')

    context = {
        'form': form,
        'patient_instance': patient,
        'prescriptions': prescriptions
    }
    return render(request, "dashboard_cashier/patient/update_patient.html", context)


def cashier_patient_details(request, id):
    patient = get_object_or_404(Patient, pk=id)
    context = {'patient': patient}
    return render(request, 'dashboard_cashier/patient/patient_details.html', context)


def handler404(request, exception):
    return render(request, '404.html', status=404)


def cashier_generate_patient_report(request):
    if request.method == 'POST':
        start_date_str = request.POST.get('start_date')
        end_date_str = request.POST.get('end_date')
        search_query = request.POST.get('search', '')
        payment_filter = request.POST.get('payment_filter', '')

        if not start_date_str or not end_date_str:
            return HttpResponse("Please provide both start and end dates.")

        try:
            start_date = datetime.strptime(start_date_str, '%Y-%m-%d').date()
            end_date = datetime.strptime(end_date_str, '%Y-%m-%d').date()
        except ValueError:
            return HttpResponse("Invalid date format. Please use YYYY-MM-DD.")

        patients = Patient.objects.filter(created_at__date__range=[start_date, end_date])

        if search_query:
            patients = patients.filter(name__icontains=search_query)

        if payment_filter == 'paid':
            patients = patients.exclude(payment__isnull=True).exclude(payment=0)
        elif payment_filter == 'unpaid':
            patients = patients.filter(payment__isnull=True) | patients.filter(payment=0)

        buffer = BytesIO()
        p = canvas.Canvas(buffer, pagesize=letter)

        p.setFont("Helvetica-Bold", 16)
        p.drawString(inch, letter[1] - inch, "Patient Report")

        headers = ['Name', 'Payment', 'Created At']
        p.setFont("Helvetica-Bold", 10)
        x = inch
        y = letter[1] - 1.5 * inch
        for header in headers:
            p.drawString(x, y, header)
            x += 2.0 * inch

        p.setFont("Helvetica", 10)
        y -= 0.3 * inch
        for patient in patients:
            x = inch
            data = [
                patient.name,
                str(patient.payment),
                patient.created_at.strftime('%Y-%m-%d %H:%M:%S'),
            ]
            for item in data:
                p.drawString(x, y, str(item))
                x += 2.0 * inch
            y -= 0.25 * inch
            if y < inch:
                p.showPage()
                p.setFont("Helvetica-Bold", 10)
                x = inch
                y = letter[1] - 1.5 * inch
                for header in headers:
                    p.drawString(x, y, header)
                    x += 2.0 * inch
                p.setFont("Helvetica", 10)
                y -= 0.3 * inch

        p.save()
        buffer.seek(0)

        response = HttpResponse(buffer, content_type='application/pdf')
        response['Content-Disposition'] = 'attachment; filename="patient_report.pdf"'
        return response
    else:
        return HttpResponse("Invalid request method.")