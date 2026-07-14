from django.forms import ModelForms
from .models import Manager

class Meta:
        model= Manager
        fields= ('__all__')
        exclude= ['user']
        