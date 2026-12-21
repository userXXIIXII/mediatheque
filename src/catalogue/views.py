from django.shortcuts import render
from .models import Livre, Dvd, Cd, JeuDePlateau

def catalogue_membre(request):
    context = {
        'livres': Livre.objects.all(),
        'dvds': Dvd.objects.all(),
        'cds': Cd.objects.all(),
        'jeux': JeuDePlateau.objects.all(),
    }
    return render(request, 'catalogue/membre/catalogue.html', context)

