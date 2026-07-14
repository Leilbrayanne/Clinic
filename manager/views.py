from django.shortcuts import render, redirect, get_object_or_404
from django.http import HttpResponse
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from django.core.paginator import Paginator
from django.db import IntegrityError
from datetime import datetime
from io import BytesIO
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter
from reportlab.lib.units import inch

from cashier.models import CashierProfile
from cashier.forms import CashierForm
from doctor.models import DoctorProfile
from doctor.forms import DoctorForm
from nurse.models import NurseProfile
from nurse.forms import NurseForm
from patient.models import Patient, InventoryItem


# ---------------------------------------------------------------------------
# Access helpers
# ---------------------------------------------------------------------------

def is_manager(user):
    return user.groups.filter(name='Manager').exists() or user.is_staff


# ---------------------------------------------------------------------------
# Manager Dashboard
# ---------------------------------------------------------------------------

@login_required
def dashboard_manager(request):
    doctor_count = DoctorProfile.objects.count()
    doctor_pending = DoctorProfile.objects.filter(approval_status='pending').count()

    nurse_count = NurseProfile.objects.count()
    nurse_waiting = NurseProfile.objects.filter(approval_status='pending').count()

    cashier_count = CashierProfile.objects.count()
    cashier_pending = CashierProfile.objects.filter(approval_status='pending').count()

    patient_count = Patient.objects.count()

    inventory_items = InventoryItem.objects.all().order_by('quantity')
    low_stock_count = 0
    out_of_stock_count = 0
    for item in inventory_items:
        if item.quantity == 0:
            out_of_stock_count += 1
        elif item.quantity <= item.reorder_level:
            low_stock_count += 1

    context = {
        'doctor_count': doctor_count,
        'doctor_pending': doctor_pending,
        'nurse_count': nurse_count,
        'nurse_waiting': nurse_waiting,
        'cashier_count': cashier_count,
        'cashier_pending': cashier_pending,
        'patient_count': patient_count,
        'inventory_items': inventory_items,
        'low_stock_count': low_stock_count,
        'out_of_stock_count': out_of_stock_count,
    }
    return render(request, 'dashboard_manager/dashboard_manager.html', context)


# ---------------------------------------------------------------------------
# PDF User Report
# ---------------------------------------------------------------------------

@login_required
@user_passes_test(is_manager)
def manager_generate_user_report(request):
    start_date_str = None
    end_date_str = None
    search_query = ''
    role_filter = ''
    email_filter = ''

    if request.method == 'POST':
        start_date_str = request.POST.get('start_date')
        end_date_str = request.POST.get('end_date')
        search_query = request.POST.get('search', '')
        role_filter = request.POST.get('role_filter', '')
        email_filter = request.POST.get('email', '').strip()
    else:
        start_date_str = request.GET.get('start_date', '2020-01-01')
        end_date_str = request.GET.get('end_date', datetime.today().strftime('%Y-%m-%d'))
        search_query = request.GET.get('search', '')
        role_filter = request.GET.get('role_filter', '')
        email_filter = request.GET.get('email', '').strip()

    try:
        start_date = datetime.strptime(start_date_str, '%Y-%m-%d').date()
        end_date = datetime.strptime(end_date_str, '%Y-%m-%d').date()
    except ValueError:
        return HttpResponse("Invalid date format. Please use YYYY-MM-DD.")

    users = User.objects.filter(date_joined__date__range=[start_date, end_date])

    if search_query:
        users = users.filter(username__icontains=search_query)

    # BUG FIX: use correct related_names (doctor_profile, nurse_profile, cashier_profile)
    if role_filter:
        if role_filter == 'doctor':
            users = users.filter(doctor_profile__isnull=False)
        elif role_filter == 'nurse':
            users = users.filter(nurse_profile__isnull=False)
        elif role_filter == 'cashier':
            users = users.filter(cashier_profile__isnull=False)

    if email_filter:
        filtered_ids = [u.id for u in users if email_filter.lower() in u.email.lower()]
        users = users.filter(id__in=filtered_ids) if filtered_ids else User.objects.none()

    buffer = BytesIO()
    p = canvas.Canvas(buffer, pagesize=letter)

    p.setFont("Helvetica-Bold", 16)
    p.drawString(inch, letter[1] - inch, "Manager User Report")

    headers = ['Username', 'Role', 'Phone', 'Email', 'Created Day']
    p.setFont("Helvetica-Bold", 10)
    x = inch
    y = letter[1] - 1.5 * inch
    for header in headers:
        p.drawString(x, y, header)
        x += 1.5 * inch

    p.setFont("Helvetica", 10)
    y -= 0.3 * inch
    for user in users:
        role = "N/A"
        phone = "N/A"

        if hasattr(user, 'doctor_profile') and user.doctor_profile:
            role = "Doctor"
            phone = user.doctor_profile.phone or "N/A"
        elif hasattr(user, 'nurse_profile') and user.nurse_profile:
            role = "Nurse"
            phone = user.nurse_profile.phone or "N/A"
        elif hasattr(user, 'cashier_profile') and user.cashier_profile:
            role = "Cashier"
            phone = user.cashier_profile.phone or "N/A"

        data = [
            user.username,
            role,
            phone,
            user.email,
            user.date_joined.strftime('%Y-%m-%d %H:%M:%S'),
        ]

        x = inch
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
    response['Content-Disposition'] = 'attachment; filename="manager_user_report.pdf"'
    return response


# ---------------------------------------------------------------------------
# Cashier Management
# ---------------------------------------------------------------------------

def cashier_view(request):
    search_query = request.GET.get('search', '')
    cashiers = CashierProfile.objects.all().order_by('-created_at')

    if search_query:
        cashiers = cashiers.filter(name__icontains=search_query)

    paginator = Paginator(cashiers, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    form = CashierForm()

    if request.method == "POST":
        if "addcashier" in request.POST:
            form = CashierForm(request.POST)
            if form.is_valid():
                username = form.cleaned_data.get('name')
                password = form.cleaned_data.get('password')

                if User.objects.filter(username=username).exists():
                    messages.error(request, "Username already exists. Please choose a different username.")
                    return redirect('cashier_view')

                try:
                    user = User.objects.create_user(username=username, password=password)
                    cashier_instance = form.save(commit=False)
                    cashier_instance.user = user
                    cashier_instance.save()
                    messages.success(request, "Cashier added successfully!")
                    return redirect('cashier_view')
                except IntegrityError:
                    messages.error(request, "An error occurred while creating the cashier. Please try again.")
                    return redirect('cashier_view')

        elif "deletecashier" in request.POST:
            cashier_id = request.POST.get("del_cashier")
            if cashier_id:
                cashier = get_object_or_404(CashierProfile, pk=cashier_id)
                cashier.delete()
                messages.success(request, "Cashier deleted successfully!")
                return redirect('cashier_view')

    context = {
        'cashiers': page_obj,
        'form': form,
        'search_query': search_query,
    }
    return render(request, 'dashboard_manager/cashier/cashier.html', context)


def update_cashier(request, id):
    cashier_instance = get_object_or_404(CashierProfile, pk=id)
    form = CashierForm(instance=cashier_instance)

    if request.method == "POST":
        form = CashierForm(request.POST, instance=cashier_instance)
        if form.is_valid():
            form.save()
            messages.success(request, "Cashier updated successfully!")
            return redirect('cashier_view')

    context = {
        'form': form,
        'cashier_instance': cashier_instance
    }
    return render(request, "dashboard_manager/cashier/update_cashier.html", context)


def cashier_list(request):
    query = request.GET.get('search', '')
    cashiers = CashierProfile.objects.all()

    if query:
        cashiers = cashiers.filter(name__istartswith=query)

    paginator = Paginator(cashiers, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    return render(request, 'cashier_list.html', {'cashiers': page_obj, 'search_query': query})


def search_cashier(request):
    if request.method == 'POST':
        q = request.POST.get('q')
        cashiers = CashierProfile.objects.filter(name__icontains=q)
        context = {'cashiers': cashiers}
        return render(request, 'dashboard_manager/cashier/cashier_list.html', context)


def cashier_details(request, id):
    cashier = get_object_or_404(CashierProfile, pk=id)
    context = {'cashier': cashier}
    return render(request, 'dashboard_manager/cashier/cashier_details_template.html', context)


# ---------------------------------------------------------------------------
# Doctor Management
# ---------------------------------------------------------------------------

def doctor_view(request):
    search_query = request.GET.get('search', '')
    doctors = DoctorProfile.objects.all().order_by('-created_at')

    if search_query:
        doctors = doctors.filter(name__icontains=search_query)

    paginator = Paginator(doctors, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    form = DoctorForm()

    if request.method == "POST":
        if "adddoctor" in request.POST:
            form = DoctorForm(request.POST)
            if form.is_valid():
                username = form.cleaned_data.get('name')
                password = form.cleaned_data.get('password')

                if User.objects.filter(username=username).exists():
                    messages.error(request, "Username already exists. Please choose a different username.")
                    return redirect('doctor_view')

                try:
                    user = User.objects.create_user(username=username, password=password)
                    doctor_instance = form.save(commit=False)
                    doctor_instance.user = user
                    doctor_instance.save()
                    messages.success(request, "Doctor added successfully!")
                    return redirect('doctor_view')
                except IntegrityError:
                    messages.error(request, "An error occurred while creating the doctor. Please try again.")
                    return redirect('doctor_view')

        elif "deletedoctor" in request.POST:
            doctor_id = request.POST.get("del_doctor")
            if doctor_id:
                doctor = get_object_or_404(DoctorProfile, pk=doctor_id)
                doctor.delete()
                messages.success(request, "Doctor deleted successfully!")
                return redirect('doctor_view')

    context = {
        'doctors': page_obj,
        'form': form,
        'search_query': search_query,
    }
    return render(request, 'dashboard_manager/doctor/doctor.html', context)


def update_doctor(request, id):
    doctor_instance = get_object_or_404(DoctorProfile, pk=id)
    form = DoctorForm(instance=doctor_instance)

    if request.method == "POST":
        form = DoctorForm(request.POST, instance=doctor_instance)
        if form.is_valid():
            form.save()
            messages.success(request, "Doctor updated successfully!")
            return redirect('doctor_view')

    context = {
        'form': form,
        'doctor_instance': doctor_instance
    }
    return render(request, "dashboard_manager/doctor/update_doctor.html", context)


def doctor_list(request):
    query = request.GET.get('search', '')
    doctors = DoctorProfile.objects.all()

    if query:
        doctors = doctors.filter(name__istartswith=query)

    paginator = Paginator(doctors, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    return render(request, 'doctor_list.html', {'doctors': page_obj, 'search_query': query})


def search_doctor(request):
    if request.method == 'POST':
        q = request.POST.get('q')
        doctors = DoctorProfile.objects.filter(name__icontains=q)
        context = {'doctors': doctors}
        return render(request, 'dashboard_manager/doctor/doctor_list.html', context)


def doctor_details(request, id):
    doctor = get_object_or_404(DoctorProfile, pk=id)
    context = {'doctor': doctor}
    return render(request, 'dashboard_manager/doctor/doctor_details.html', context)


# ---------------------------------------------------------------------------
# Nurse Management
# ---------------------------------------------------------------------------

def nurse_view(request):
    search_query = request.GET.get('search', '')
    nurses = NurseProfile.objects.all().order_by('-created_at')

    if search_query:
        nurses = nurses.filter(name__icontains=search_query)

    paginator = Paginator(nurses, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    form = NurseForm()

    if request.method == "POST":
        if "addnurse" in request.POST:
            form = NurseForm(request.POST)
            if form.is_valid():
                username = form.cleaned_data.get('name')
                password = form.cleaned_data.get('password')

                if User.objects.filter(username=username).exists():
                    messages.error(request, "Username already exists. Please choose a different username.")
                    return redirect('nurse_view')

                try:
                    user = User.objects.create_user(username=username, password=password)
                    nurse_instance = form.save(commit=False)
                    nurse_instance.user = user
                    nurse_instance.save()
                    messages.success(request, "Nurse added successfully!")
                    return redirect('nurse_view')
                except IntegrityError:
                    messages.error(request, "An error occurred while creating the nurse. Please try again.")
                    return redirect('nurse_view')

        elif "deletenurse" in request.POST:
            nurse_id = request.POST.get("del_nurse")
            if nurse_id:
                nurse = get_object_or_404(NurseProfile, pk=nurse_id)
                nurse.delete()
                messages.success(request, "Nurse deleted successfully!")
                return redirect('nurse_view')

    context = {
        'nurses': page_obj,
        'form': form,
        'search_query': search_query,
    }
    return render(request, 'dashboard_manager/nurse/nurse.html', context)


def update_nurse(request, id):
    nurse_instance = get_object_or_404(NurseProfile, pk=id)
    form = NurseForm(instance=nurse_instance)

    if request.method == "POST":
        form = NurseForm(request.POST, instance=nurse_instance)
        if form.is_valid():
            form.save()
            messages.success(request, "Nurse updated successfully!")
            return redirect('nurse_view')

    context = {
        'form': form,
        'nurse_instance': nurse_instance
    }
    return render(request, "dashboard_manager/nurse/update_nurse.html", context)


def nurse_list(request):
    query = request.GET.get('search', '')
    nurses = NurseProfile.objects.all()

    if query:
        nurses = nurses.filter(name__istartswith=query)

    paginator = Paginator(nurses, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    return render(request, 'nurse_list.html', {'nurses': page_obj, 'search_query': query})


def search_nurse(request):
    if request.method == 'POST':
        q = request.POST.get('q')
        nurses = NurseProfile.objects.filter(name__icontains=q)
        context = {'nurses': nurses}
        return render(request, 'dashboard_manager/nurse/nurse_list.html', context)


def nurse_details(request, id):
    nurse = get_object_or_404(NurseProfile, pk=id)
    context = {'nurse': nurse}
    return render(request, 'dashboard_manager/nurse/nurse_details.html', context)