from django import forms
from .models import CashierProfile


class CashierForm(forms.ModelForm):
    password = forms.CharField(widget=forms.PasswordInput(), required=True)

    class Meta:
        model = CashierProfile
        fields = ['name', 'phone', 'email', 'address', 'date_of_birth', 'gender']
        widgets = {
            'date_of_birth': forms.DateInput(attrs={'type': 'date'}),
        }