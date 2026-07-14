from django.db import models
from django.contrib.auth.models import User

class Patient(models.Model):
    PENDING = 'pending'
    APPROVED = 'approved'
    REJECTED = 'rejected'
    
    STATUS_CHOICES = [
        (PENDING, 'Pending'),
        (APPROVED, 'Approved'),
        (REJECTED, 'Rejected'),
    ]
    
    name = models.CharField(max_length=500)
    phone = models.CharField(max_length=500)
    email = models.EmailField(max_length=500)
    address = models.CharField(max_length=500)
    gender = models.CharField(max_length=6)
    date_of_birth = models.DateField()
    reason = models.CharField(max_length=500)
    payment = models.IntegerField(blank=True, null=True)
    weight = models.DecimalField(max_digits=5, decimal_places=2, blank=True, null=True)
    height = models.DecimalField(max_digits=5, decimal_places=2, blank=True, null=True)
    temperature = models.DecimalField(max_digits=4, decimal_places=1, blank=True, null=True)
    tension = models.IntegerField(blank=True, null=True)
    age = models.IntegerField(blank=True, null=True)
    approval_status = models.CharField(max_length=10, choices=STATUS_CHOICES, default=PENDING)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='patient', null=True, blank=True)

    def __str__(self):
        return self.name


class Prescription(models.Model):
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE, related_name='prescriptions')
    doctor_name = models.CharField(max_length=255)
    medications = models.TextField(help_text="Format: Medication Name - Dosage - Frequency")
    instructions = models.TextField(blank=True, null=True, help_text="Special instructions, duration, etc.")
    barcode_id = models.CharField(max_length=50, unique=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    is_filled = models.BooleanField(default=False)

    def save(self, *args, **kwargs):
        if not self.barcode_id:
            import uuid
            self.barcode_id = "RX-" + str(uuid.uuid4().hex[:10]).upper()
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.barcode_id} - {self.patient.name}"


class AuditLog(models.Model):
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    username = models.CharField(max_length=255)
    role = models.CharField(max_length=100)
    action = models.CharField(max_length=255)
    patient_name = models.CharField(max_length=255)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    timestamp = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.timestamp} - {self.username} ({self.role}) - {self.action} on {self.patient_name}"


class InventoryItem(models.Model):
    CATEGORY_CHOICES = [
        ('medication', 'Medication / Therapeutic'),
        ('surgical', 'Surgical Equipment'),
        ('sterile', 'Sterile Supplies'),
        ('vaccine', 'Vaccines / Immunizations'),
        ('other', 'General Clinical Supply')
    ]

    name = models.CharField(max_length=255, unique=True)
    category = models.CharField(max_length=100, choices=CATEGORY_CHOICES, default='medication')
    quantity = models.PositiveIntegerField(default=100)
    reorder_level = models.PositiveIntegerField(default=20, help_text="Alert threshold for restocking")
    price_per_unit = models.DecimalField(max_digits=8, decimal_places=2, default=0.00)
    updated_at = models.DateTimeField(auto_now=True)

    @property
    def stock_status(self):
        if self.quantity == 0:
            return 'out_of_stock'
        elif self.quantity <= self.reorder_level:
            return 'low_stock'
        return 'adequate'

    def __str__(self):
        return f"{self.name} ({self.quantity} left)"
