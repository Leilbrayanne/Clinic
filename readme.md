# Clinic Management System - Aetheria Suite

## 🌟 Overview
The **Aetheria Clinic Management System** is a production-grade, Django-powered healthcare platform designed to orchestrate clinical operations. By linking medical registration, vital checking, appointment scheduling, billing, and patient records into one cohesive database, the system ensures a unified workflow for all staff profiles.

The frontend is styled using a modern **glassmorphic design system** featuring Outfit/Inter typography, harmonious slate/teal palettes, smooth micro-animations, and dynamic visual state indicators.

---

## 🔒 Role-Based Portals & Core Workflows

1. **Manager Control Panel (`/dashboard_manager/`):**
   - Approve, reject, or audit cashier, doctor, and nurse profiles.
   - Live system-wide metrics grids.
   - Instant automated system user audits downloaded as a **PDF report** via a GET/POST pipeline.

2. **Cashier Intake Workspace (`/dashboard_cashier/`):**
   - Register walk-in patient profiles (demographics, billing constraints).
   - Track and mark registration payment status (collected/pending).
   - Dedicated patient query and audit directories.

3. **Nurse Triage Workspace (`/dashboard_nurse/`):**
   - Live triage queue pulling directly from registered patients.
   - Record patient-specific physical vitals (age, height, weight, body temperature, and blood pressure) with one-click intake forms.

4. **Doctor Consultation Workspace (`/dashboard_doctor/`):**
   - Dedicated Patient Directories showing vital status ("Vitals Ready" vs "Pending").
   - Record diagnosis notes and medical histories.
   - Full appointment scheduling calendars (book, completed, cancel consultations).
   - Public Intake Requests Board: Interactive inquiry triaging using **AJAX dismissal animations**.

5. **Patient Health Portal (`/dashboard_patient/`):**
   - Live patient account workspace.
   - View recorded clinical vitals history and doctor consultations.
   - Book new consultation requests.

---

## 🛠️ Technology Stack
- **Backend Core**: Python 3 & Django 5.1.7 (strictly aligned migration trees)
- **Database**: SQLite (fully synchronized, optimized indexes)
- **Frontend Architecture**: Glassmorphic HTML5 Templates, Vanilla CSS, FontAwesome 6, and AJAX/Fetch integrations.
- **Reporting Engine**: ReportLab (dynamic PDF generation)

---

## 🚀 Getting Started (Development)

### 1. Set Up and Dependencies
Ensure your virtual environment is active and all required libraries are installed:
```bash
myvenv\Scripts\activate
pip install django django-crispy-forms crispy-bootstrap4 crispy-bootstrap5 reportlab
```

### 2. Verify Database Integrity
The SQLite database schema is fully synchronized. Verify compile stability at any time using:
```bash
python manage.py check
```

### 3. Launch Development Server
Launch the clinical platform:
```bash
python manage.py runserver
```
Once started, navigate your browser to `http://127.0.0.1:8000/home/` to interact with the high-end portal landing page.

---

## 📁 Workspace Map

- **`templates/`**: Central layout engine containing the responsive base wrapper, logins, landing page, and all administrative sub-portals.
- **`user/`**: Authentication controllers, secure session managers, and custom staff approval validators.
- **`patient/`**, **`doctor/`**, **`nurse/`**, **`cashier/`**: App-level schemas, database migration records, views, and routing tables.
- **`appointment/`**: Scheduling engines, date-interval validators, and calendars.
- **`contactrequest/`**: Web inquiries handler and asynchronous AJAX controllers.
