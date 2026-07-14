from django.shortcuts import render, redirect, get_object_or_404
from django.core.paginator import Paginator
from django.contrib import messages
from .models import Appointment
from .forms import AppointmentForm
def appointment_view(request):
    search_query = request.GET.get('search', '')
    appointments = Appointment.objects.all().order_by('-created_at')

    # Apply search filter if query exists
    if search_query:
        from django.db.models import Q
        appointments = appointments.filter(
            Q(patient__name__icontains=search_query) |
            Q(reason__icontains=search_query)
        )

    paginator = Paginator(appointments, 10)  # Paginate appointments, 10 per page
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    form = AppointmentForm()

    if request.method == "POST":
        if "addappointment" in request.POST:
            # Handle adding a new appointment
            form = AppointmentForm(request.POST)
            if form.is_valid():
                appt = form.save()  # Save the appointment to the database
                
                # Dynamic Automated Triage & Booking Email
                from django.core.mail import send_mail
                subject = f"🩺 Aetheria Appointment Confirmed - {appt.patient.name}"
                message = (
                    f"Hello {appt.patient.name},\n\n"
                    f"Your medical consultation at Aetheria Clinic is confirmed!\n\n"
                    f"Details:\n"
                    f" - Doctor: Dr. {appt.doctor.name}\n"
                    f" - Date: {appt.date}\n"
                    f" - Time: {appt.start_time} - {appt.end_time}\n"
                    f" - Reason: {appt.reason}\n\n"
                    f"Thank you for choosing Aetheria Clinic for your professional healthcare.\n\n"
                    f"Sincerely,\n"
                    f"Aetheria Operations & Triage Triage Suite\n"
                )
                try:
                    send_mail(
                        subject,
                        message,
                        'notifications@aetheriaclinic.com',
                        [appt.patient.email, appt.doctor.email],
                        fail_silently=True
                    )
                except Exception:
                    pass
                
                messages.success(request, "Appointment added successfully!")
                return redirect('appointment_view')  # Redirect to appointment view after successful addition

        elif "deleteappointment" in request.POST:
            # Handle deleting an appointment
            appointment_id = request.POST.get("del_appointment")
            if appointment_id:
                appointment = get_object_or_404(Appointment, pk=appointment_id)
                appointment.delete()
                messages.success(request, "Appointment deleted successfully!")
                return redirect('appointment_view')  # Redirect back to appointment view after deletion

    context = {
        'appointments': page_obj,
        'form': form,
        'search_query': search_query,
    }
    return render(request, 'dashboard_doctor/appointment/appointment.html', context)




# View for updating an appointment's details
def update_appointment(request, id):
    # Get the appointment instance or return 404
    appointment_instance = get_object_or_404(Appointment, pk=id)
    
    if request.method == "POST":
        # Process the form submission
        form = AppointmentForm(request.POST, instance=appointment_instance)
        if form.is_valid():
            form.save()
            messages.success(request, "Appointment updated successfully!")
            return redirect('appointment_view')
        else:
            # Add error handling for invalid form
            messages.error(request, "Please correct the errors below.")
    else:
        # For GET requests, initialize the form with the appointment instance
        form = AppointmentForm(instance=appointment_instance)
    
    # Context for rendering the template
    context = {
        'form': form,
        'appointment_instance': appointment_instance
    }
    
    return render(request, "dashboard_doctor/appointment/update_appointment.html", context)

# View for listing appointments with pagination and search
def appointment_list(request):
    query = request.GET.get('search', '')
    appointments = Appointment.objects.all()
    
    if query:
         from django.db.models import Q
         appointments = appointments.filter(
             Q(patient__name__icontains=query) | Q(reason__icontains=query)
         )

    paginator = Paginator(appointments, 10)  # Show 10 results per page
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    return render(request, 'appointment_list.html', {'appointments': page_obj, 'search_query': query})

# Search for an appointment
def search_appointment(request):
    if request.method == 'POST':
        q = request.POST.get('q')
        from django.db.models import Q
        appointments = Appointment.objects.filter(
            Q(patient__name__icontains=q) | Q(reason__icontains=q)
        )
        context = {'appointments': appointments}

        return render(request, 'dashboard_doctor/appointment/appointment_list.html', context)

# View for displaying appointment details
def appointment_details(request, id):
    # Get the appointment object by ID
    appointment = get_object_or_404(Appointment, pk=id)

    # Pass the appointment to the template context
    context = {
        'appointment': appointment,
    }

    # Render the appointment details page
    return render(request, 'dashboard_doctor/appointment/appointment_details.html', context)


from django.http import HttpResponse
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from reportlab.lib.units import inch
from io import BytesIO
from datetime import datetime
from .models import Appointment  # Import your Appointment model
from django.db import models


def generate_appointment_report(request):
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
                models.Q(patient__name__icontains=search_query) |
                models.Q(doctor__name__icontains=search_query)
            )

        if status_filter:
            appointments = appointments.filter(status=status_filter)

        buffer = BytesIO()
        p = canvas.Canvas(buffer, pagesize=letter)

        # Title
        p.setFont("Helvetica-Bold", 16)
        p.drawString(inch, letter[1] - inch, "Appointment Report")

        # Headers (Filtered Columns)
        headers = ['Doctor Name', 'Patient Name', 'Date', 'Start Time', 'End Time', 'Status']
        p.setFont("Helvetica-Bold", 10)
        x = inch
        y = letter[1] - 1.5 * inch
        for header in headers:
            p.drawString(x, y, header)
            x += 1.5 * inch  # Adjusted spacing

        # Data (Filtered Columns)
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
                x += 1.5 * inch # Adjusted spacing
            y -= 0.25 * inch
            if y < inch:  # new page if the content goes off the page
                p.showPage()
                p.setFont("Helvetica-Bold", 10)
                x = inch
                y = letter[1] - 1.5 * inch
                for header in headers:
                    p.drawString(x, y, header)
                    x += 1.5 * inch # Adjusted spacing
                p.setFont("Helvetica", 10)
                y -= 0.3 * inch

        p.save()
        buffer.seek(0)

        response = HttpResponse(buffer, content_type='application/pdf')
        response['Content-Disposition'] = 'attachment; filename="appointment_report.pdf"'
        return response
    else:
        return HttpResponse("Invalid request method.")