from django import forms
from .models import NurseProfile


class NurseForm(forms.ModelForm):
    password = forms.CharField(widget=forms.PasswordInput(), required=True)

    class Meta:
        model = NurseProfile
        fields = ['name', 'phone', 'email', 'address', 'date_of_birth', 'gender', 'experience_years']
        widgets = {
            'date_of_birth': forms.DateInput(attrs={'type': 'date'}),
        }