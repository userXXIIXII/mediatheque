from django.shortcuts import render, redirect
from .models import Livre, Dvd, Cd, JeuDePlateau, Emprunteur
from .forms import EmprunteurForm

def menuMembre(request):
    context = {
        'livres': Livre.objects.all(),
        'dvds': Dvd.objects.all(),
        'cds': Cd.objects.all(),
        'jeux': JeuDePlateau.objects.all(),
    }
    return render(request, 'catalogue/membre/menuMembre.html', context)

def menuBibliothecaire(request):
    context = {
        'membres': Emprunteur.objects.all(),
        'livres': Livre.objects.all(),
        'dvds': Dvd.objects.all(),
        'cds': Cd.objects.all(),
        'jeux': JeuDePlateau.objects.all(),
    }
    return render(request, 'catalogue/bibliothecaire/menuBibliothecaire.html', context)

def creerMembre(request):
    if request.method == 'POST':
        form = EmprunteurForm(request.POST)
        if form.is_valid():
            form.save()     #fait l'équivalent d'un INSERT INTO en base MySQL
            return redirect('menuBibliothecaire')
    else:
        form = EmprunteurForm()
    return render(request, 'catalogue/bibliothecaire/creerMembre.html', {'form': form})