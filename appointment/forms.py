from django import forms
from .models import Appointment

class AppointmentForm(forms.ModelForm):
    class Meta:
        model = Appointment
        fields = ['doctor','date', 'patient', 'start_time', 'end_time', 'status', 'reason']
        
        widgets = {
                    'date': forms.DateInput(attrs={'type': 'date'}),
                    'start_time': forms.TimeInput(attrs={'type': 'time'}),
                    'end_time': forms.TimeInput(attrs={'type': 'time'}),
                }
