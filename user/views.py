from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from manager.models import Manager
from doctor.models import DoctorProfile
from nurse.models import NurseProfile
from cashier.models import CashierProfile
from patient.models import Patient


def login_view(request):
    if request.user.is_authenticated:
        return redirect_role_dashboard(request.user)

    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')

        user = authenticate(request, username=username, password=password)
        if user is not None:
            if (hasattr(user, 'manager') and user.manager) or user.is_staff or user.is_superuser:
                login(request, user)
                messages.success(request, f"Welcome back, {user.username}!")
                return redirect_role_dashboard(user)

            elif hasattr(user, 'doctor_profile') and user.doctor_profile:
                if user.doctor_profile.approval_status == 'approved':
                    login(request, user)
                    messages.success(request, f"Welcome back, Dr. {user.doctor_profile.name}!")
                    return redirect('dashboard_doctor')
                elif user.doctor_profile.approval_status == 'pending':
                    messages.warning(request, "Your doctor profile is still pending manager approval.")
                else:
                    messages.error(request, "Your doctor profile registration has been rejected.")

            elif hasattr(user, 'nurse_profile') and user.nurse_profile:
                if user.nurse_profile.approval_status == 'approved':
                    login(request, user)
                    messages.success(request, f"Welcome back, Nurse {user.nurse_profile.name}!")
                    return redirect('dashboard_nurse')
                elif user.nurse_profile.approval_status == 'pending':
                    messages.warning(request, "Your nurse profile is still pending manager approval.")
                else:
                    messages.error(request, "Your nurse profile registration has been rejected.")

            elif hasattr(user, 'cashier_profile') and user.cashier_profile:
                if user.cashier_profile.approval_status == 'approved':
                    login(request, user)
                    messages.success(request, f"Welcome back, Cashier {user.cashier_profile.name}!")
                    return redirect('dashboard_cashier')
                elif user.cashier_profile.approval_status == 'pending':
                    messages.warning(request, "Your cashier profile is still pending manager approval.")
                else:
                    messages.error(request, "Your cashier profile registration has been rejected.")

            elif hasattr(user, 'patient') and user.patient:
                login(request, user)
                messages.success(request, f"Welcome, {user.patient.name}!")
                return redirect('dashboard_patient')

            else:
                messages.error(request, "Your account has no valid role or profile in this clinic system.")
        else:
            messages.error(request, "Invalid username or password.")

    return render(request, 'user/login.html')


def redirect_role_dashboard(user):
    if (hasattr(user, 'manager') and user.manager) or user.is_staff or user.is_superuser:
        return redirect('dashboard_manager')
    elif hasattr(user, 'doctor_profile') and user.doctor_profile:
        return redirect('dashboard_doctor')
    elif hasattr(user, 'nurse_profile') and user.nurse_profile:
        return redirect('dashboard_nurse')
    elif hasattr(user, 'cashier_profile') and user.cashier_profile:
        return redirect('dashboard_cashier')
    elif hasattr(user, 'patient') and user.patient:
        return redirect('dashboard_patient')
    return redirect('home')


def logout_view(request):
    logout(request)
    messages.success(request, "You have been logged out successfully.")
    return redirect('login')