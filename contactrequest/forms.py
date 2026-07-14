from django import forms
from .models import ContactRequest  # Import the ContactRequest model

class ContactForm(forms.ModelForm):
    """
    Form for handling contact requests.
    """
    class Meta:
        model = ContactRequest
        fields = ['fullname', 'email', 'phone', 'service', 'appointmentDate', 'message']  # Specify the fields to include in the form
        widgets = {
            'appointmentDate': forms.DateInput(attrs={'type': 'date'}), #sets the input type of appointmentDate to date.
            'message': forms.Textarea(attrs={'rows': 4}),  # Customize the message field
        }
    
    def __init__(self, *args, **kwargs): # added the init method
        super().__init__(*args, **kwargs)
        # Here you can customize the labels, help_texts, etc.
        self.fields['fullname'].label = "Your Full Name"
        self.fields['email'].help_text = "Please enter a valid email address."
        self.fields['phone'].label = "Phone Number"
        self.fields['service'].label = "Service Required"
        self.fields['appointmentDate'].label = "Preferred Appointment Date"
        self.fields['message'].label = "Additional Information (Optional)"