from django import forms
from django.contrib.auth.models import User
from .models import DoctorProfile


class DoctorForm(forms.ModelForm):
    password = forms.CharField(widget=forms.PasswordInput)

    class Meta:
        model = DoctorProfile
        fields = ['name', 'phone', 'email', 'address', 'date_of_birth',
                  'gender', 'specialization', 'experience_years', 'available_days']
        exclude = ['user']