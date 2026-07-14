# Clinic Management System - Software Requirements & Architecture

## 1. Introduction
The Clinic Management System is a Django-based monolithic web application designed to streamline healthcare operations. It centralizes the management of doctors, nurses, cashiers, patients, and administrative staff, providing dedicated dashboards and workflows for each role.

### 1.1 Purpose
The system aims to digitize clinic operations, from patient appointment scheduling and contact requests to doctor availability management and billing/cashier duties.

### 1.2 Target Stakeholders
- **Patients**: Request appointments, contact the clinic, and manage their health records.
- **Doctors**: View scheduled appointments, manage their availability, and handle patient cases.
- **Nurses**: Assist doctors, manage patient queues, and handle preliminary care.
- **Cashiers**: Handle patient billing, invoices, and payment tracking.
- **Managers/Admins**: Oversee the entire clinic, approve staff registrations, and generate operational reports.

---

## 2. System Architecture

### 2.1 Monolithic Architecture
The application is built using the Django web framework, following the Model-View-Template (MVT) architectural pattern. It is structured into multiple Django apps representing distinct business domains:
- `appointment`: Manages scheduling and appointment lifecycles.
- `cashier`: Manages billing staff and financial operations.
- `clinic`: The core project configuration, routing, and settings.
- `contactrequest`: Handles inquiries and public appointment requests.
- `doctor`: Manages doctor profiles, availability, and specializations.
- `manager`: Administrative controls and reporting.
- `nurse`: Nurse profiles and operational duties.
- `patient`: Patient profiles and medical history.
- `user`: Shared user authentication and role management utilities.

### 2.2 Technology Stack
- **Backend Framework**: Python (Django 5.1.7)
- **Database**: SQLite (Development) / PostgreSQL (Target Production)
- **Frontend Templates**: Django Templates, Crispy Forms, Bootstrap 4/5
- **Authentication**: Django's built-in authentication system extended with One-to-One profile models.

---

## 3. Data Models & Roles

### 3.1 Role-Based Access Control
The system extends the default Django `User` model using `OneToOneField` relationships for each specific role (`Doctor`, `Cashier`, `Manager`, `Patient`, `Nurse`). 
Staff registrations often involve an `approval_status` (Pending, Approved, Rejected) flow managed by the `Manager`.

### 3.2 Core Entities
- **Doctor**: Stores specialization, years of experience, available days, and approval status.
- **Patient**: Stores patient demographic and health information.
- **Appointment**: Links a `Doctor` and a `Patient`. Tracks `date`, `start_time`, `end_time`, `reason`, and `status` (Scheduled, Completed, Cancelled).
- **ContactRequest**: Captures public inquiries with fields for `fullname`, `service` requested, `appointmentDate`, and an approval lifecycle.
- **Cashier / Manager**: Administrative roles with specific dashboard access.

---

## 4. Current State & Known Issues
Currently, the codebase requires restoration of several critical application modules. The `patient`, `nurse`, and `user` Django app directories are defined in `INSTALLED_APPS` but are missing from the file system. This causes a `ModuleNotFoundError` during server startup, preventing the system from running. 

**Immediate Development Priorities:**
1. Rebuild or restore the `patient`, `nurse`, and `user` applications.
2. Synchronize database migrations.
3. Complete the dashboard views for each role.
