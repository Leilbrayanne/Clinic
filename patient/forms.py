from django import forms
from .models import Patient

class PatientForm(forms.ModelForm):
    class Meta:
        model = Patient
        fields = [
            'name', 'phone', 'email', 'address', 'date_of_birth', 'gender', 
            'weight', 'height', 'temperature', 'tension', 'age', 'reason', 'payment'
        ]
        widgets = {
            'date_of_birth': forms.DateInput(attrs={'type': 'date'}),
        }
