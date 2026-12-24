from django import forms
from .models import Emprunteur

class EmprunteurForm(forms.ModelForm):
    class Meta:
        model = Emprunteur
        fields = [
            'nom'
        ]

class EmprunteurModifierForm(forms.ModelForm):
    class Meta:
        model = Emprunteur
        fields = ['nom', 'bloque']