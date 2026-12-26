from django import forms
from .models import Emprunteur, Livre, Dvd, Cd, JeuDePlateau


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

class LivreForm(forms.ModelForm):
    class Meta:
        model = Livre
        fields = ['nom', 'auteur']

class DvdForm(forms.ModelForm):
    class Meta:
        model = Dvd
        fields = ['nom', 'realisateur']

class CdForm(forms.ModelForm):
    class Meta:
        model = Cd
        fields = ['nom', 'artiste']

class JeuDePlateauForm(forms.ModelForm):
    class Meta:
        model = JeuDePlateau
        fields = ['nom', 'createur']

# Pas forms.ModelForm mais forms.Form car il n'est lié à aucune table et n'a pas de méthode form.save()
# Il sert uniquement à récupérer et valider des données
class EmpruntForm(forms.Form):
    emprunteur = forms.ModelChoiceField(
        queryset=Emprunteur.objects.all(),
        label="Choisir un membre",
    )