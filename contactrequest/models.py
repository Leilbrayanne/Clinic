from django.db import models

class ContactRequest(models.Model):
    PENDING = 'pending'
    APPROVED = 'approved'
    REJECTED = 'rejected'
    
    STATUS_CHOICES = [
        (PENDING, 'Pending'),
        (APPROVED, 'Approved'),
        (REJECTED, 'Rejected'),
    ]
    
    approval_status = models.CharField(
        max_length=10,
        choices=STATUS_CHOICES,
        default=PENDING,
    )
        
    fullname = models.CharField(max_length=100)
    email = models.EmailField()
    phone = models.CharField(max_length=20)
    service = models.CharField(max_length=50)
    appointmentDate = models.DateField()
    message = models.TextField(blank=True, null=True)  # Make message optional
    created_at = models.DateTimeField(auto_now_add=True) #add

    def __str__(self):
        return f"{self.fullname} - {self.service} - {self.appointmentDate}"