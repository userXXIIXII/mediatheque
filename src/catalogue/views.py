from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from .models import Livre, Dvd, Cd, JeuDePlateau, Emprunteur
from .forms import EmprunteurForm, EmprunteurModifierForm, EmpruntForm, LivreForm, DvdForm, CdForm, JeuDePlateauForm

import logging

logger = logging.getLogger('mediatheque')

def menuMembre(request):
    context = {
        'livres': Livre.objects.all(),
        'dvds': Dvd.objects.all(),
        'cds': Cd.objects.all(),
        'jeux': JeuDePlateau.objects.all(),
    }
    return render(request, 'catalogue/membre/menuMembre.html', context)

@login_required
def menuBibliothecaire(request):
    context = {
        'membres': Emprunteur.objects.all(),
        'livres': Livre.objects.all(),
        'dvds': Dvd.objects.all(),
        'cds': Cd.objects.all(),
        'jeux': JeuDePlateau.objects.all(),
    }
    return render(request, 'catalogue/bibliothecaire/menuBibliothecaire.html', context)

@login_required
def creerMembre(request):
    if request.method == 'POST':
        form = EmprunteurForm(request.POST)
        if form.is_valid():
            membre = form.save()     #fait l'équivalent d'un INSERT INTO en base MySQL
            logger.info("Création du membre %s (ID : %s)", membre.nom, membre.id)
            return redirect('menuBibliothecaire')
    else:
        form = EmprunteurForm()
    return render(request, 'catalogue/bibliothecaire/creerMembre.html', {'form': form})

@login_required
def supprimerMembre(request, membre_id):
    membre = get_object_or_404(Emprunteur, id=membre_id) #récupère le membre ou renvoie une erreur 404 si ID n'existe pas
    if request.method == 'POST':
        logger.info("Suppression du membre %s (ID : %s)", membre.nom, membre.id)
        membre.delete()
        return redirect('menuBibliothecaire')
    return render(request, 'catalogue/bibliothecaire/supprimerMembre.html', {'membre': membre})

@login_required
def modifierMembre(request, membre_id):
    membre = get_object_or_404(Emprunteur, id=membre_id)
    if request.method == 'POST':
        # instance=membre dit à Django de mettre à jour ce membre au lieu d'en créer un nouveau
        form = EmprunteurModifierForm(request.POST, instance=membre)
        if form.is_valid():
            form.save()
            logger.info("Modification du membre %s (ID : %s)", membre.nom, membre.id)
            return redirect('menuBibliothecaire')
    else:
        # en GET préremplit le formulaire avec les données actuelles du membre
        form = EmprunteurModifierForm(instance=membre)
    return render(request, 'catalogue/bibliothecaire/modifierMembre.html', {'form': form, 'membre': membre})

@login_required
def ajouterMedia(request, form_class, titre):
    if request.method == 'POST':
        form = form_class(request.POST)
        if form.is_valid():
            media = form.save()
            logger.info("Ajout du média %s (ID : %s)", media.nom, media.id)
            return redirect('menuBibliothecaire')
    else:
        form = form_class()

    return render(
        request,
        'catalogue/bibliothecaire/ajouterMedia.html',
        {'form': form, 'titre': titre},
    )

@login_required
def ajouterLivre(request):
    return ajouterMedia(request, LivreForm, 'Ajouter un Livre')

@login_required
def ajouterDvd(request):
    return ajouterMedia(request, DvdForm, 'Ajouter un Dvd')

@login_required
def ajouterCd(request):
    return ajouterMedia(request, CdForm, 'Ajouter un Cd')

@login_required
def ajouterJeu(request):
    return ajouterMedia(request, JeuDePlateauForm, 'Ajouter un Jeu')

@login_required
def supprimerMedia(request, model_class, media_id, type_media):
    media = get_object_or_404(model_class, id=media_id)

    if request.method == 'POST':
        logger.info("Suppression du média %s (ID : %s)", media.nom, media.id)
        media.delete()
        return redirect('menuBibliothecaire')

    return render(
        request,
        'catalogue/bibliothecaire/supprimerMedia.html',
        {'media': media, 'type_media': type_media},
    )


@login_required
def supprimerLivre(request, media_id):
    return supprimerMedia(request, Livre, media_id, "ce livre")


@login_required
def supprimerDvd(request, media_id):
    return supprimerMedia(request, Dvd, media_id, "ce DVD")

@login_required
def supprimerCd(request, media_id):
    return supprimerMedia(request, Cd, media_id, "ce CD")

@login_required
def supprimerJeu(request, media_id):
    return supprimerMedia(request, JeuDePlateau, media_id, "ce jeu de plateau")


@login_required
def emprunterMedia(request, model_class, media_id):
    media = get_object_or_404(model_class, id=media_id)
    erreur = None

    if request.method == 'POST':
        form = EmpruntForm(request.POST)
        if form.is_valid():
            emprunteur = form.cleaned_data['emprunteur']
            try:
                media.emprunter(emprunteur)
                logger.info("Emprunt du média %s par %s", media.nom, emprunteur.nom)
                return redirect('menuBibliothecaire')
            except ValueError as e:
                erreur = str(e)
                logger.warning("Refus d'emprunt pour %s par %s : %s", media.nom, emprunteur.nom, erreur)
    else:
        form = EmpruntForm()

    return render(
        request,
        'catalogue/bibliothecaire/emprunterMedia.html',
        {'form': form, 'media': media, 'erreur': erreur},
    )

@login_required
def emprunterLivre(request, media_id):
    return emprunterMedia(request, Livre, media_id)

@login_required
def emprunterDvd(request, media_id):
    return emprunterMedia(request, Dvd, media_id)

@login_required
def emprunterCd(request, media_id):
    return emprunterMedia(request, Cd, media_id)


@login_required
def rendreMedia(request, model_class, media_id):
    media = get_object_or_404(model_class, id=media_id)

    if request.method == 'POST':
        media.rendre()
        logger.info("Retour du média %s", media.nom)
        return redirect('menuBibliothecaire')

    return render(
        request,
        'catalogue/bibliothecaire/rendreMedia.html',
        {'media': media},
    )

@login_required
def rendreLivre(request, media_id):
    return rendreMedia(request, Livre, media_id)

@login_required
def rendreDvd(request, media_id):
    return rendreMedia(request, Dvd, media_id)

@login_required
def rendreCd(request, media_id):
    return rendreMedia(request, Cd, media_id)