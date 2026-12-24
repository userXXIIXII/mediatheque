from django.shortcuts import render, redirect, get_object_or_404
from .models import Livre, Dvd, Cd, JeuDePlateau, Emprunteur
from .forms import EmprunteurForm, EmprunteurModifierForm, LivreForm, DvdForm, CdForm, JeuDePlateauForm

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

def supprimerMembre(request, membre_id):
    membre = get_object_or_404(Emprunteur, id=membre_id) #récupère le membre ou renvoie une erreur 404 si ID n'existe pas
    if request.method == 'POST':
        membre.delete()
        return redirect('menuBibliothecaire')
    return render(request, 'catalogue/bibliothecaire/supprimerMembre.html', {'membre': membre})

def modifierMembre(request, membre_id):
    membre = get_object_or_404(Emprunteur, id=membre_id)
    if request.method == 'POST':
        # instance=membre dit à Django de mettre à jour ce membre au lieu d'en créer un nouveau
        form = EmprunteurModifierForm(request.POST, instance=membre)
        if form.is_valid():
            form.save()
            return redirect('menuBibliothecaire')
    else:
        # en GET préremplit le formulaire avec les données actuelles du membre
        form = EmprunteurModifierForm(instance=membre)
    return render(request, 'catalogue/bibliothecaire/modifierMembre.html', {'form': form, 'membre': membre})

def ajouterMedia(request, form_class, titre):
    if request.method == 'POST':
        form = form_class(request.POST)
        if form.is_valid():
            form.save()
            return redirect('menuBibliothecaire')
    else:
        form = form_class()

    return render(
        request,
        'catalogue/bibliothecaire/ajouterMedia.html',
        {'form': form, 'titre': titre},
    )

def ajouterLivre(request):
    return ajouterMedia(request, LivreForm, 'Ajouter un Livre')

def ajouterDvd(request):
    return ajouterMedia(request, DvdForm, 'Ajouter un Dvd')

def ajouterCd(request):
    return ajouterMedia(request, CdForm, 'Ajouter un Cd')

def ajouterJeu(request):
    return ajouterMedia(request, JeuDePlateauForm, 'Ajouter un Jeu')