import logging

from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render

from .forms import (
    CdForm,
    DvdForm,
    EmpruntForm,
    EmprunteurForm,
    EmprunteurModifierForm,
    JeuDePlateauForm,
    LivreForm,
)
from .models import Cd, Dvd, Emprunteur, JeuDePlateau, Livre

logger = logging.getLogger('mediatheque')


# ==========================================
# 1. ACCÈS PUBLIC & TABLEAU DE BORD
# ==========================================

def menuMembre(request):
    """Affiche le catalogue complet en consultation libre (sans connexion)."""
    context = {
        'livres': Livre.objects.all(),
        'dvds': Dvd.objects.all(),
        'cds': Cd.objects.all(),
        'jeux': JeuDePlateau.objects.all(),
    }
    return render(request, 'catalogue/membre/menuMembre.html', context)


@login_required
def menuBibliothecaire(request):
    """Affiche le tableau de bord complet réservé au bibliothécaire."""
    context = {
        'membres': Emprunteur.objects.all(),
        'livres': Livre.objects.all(),
        'dvds': Dvd.objects.all(),
        'cds': Cd.objects.all(),
        'jeux': JeuDePlateau.objects.all(),
    }
    return render(request, 'catalogue/bibliothecaire/menuBibliothecaire.html', context)


# ==========================================
# 2. GESTION DES MEMBRES (CRUD)
# ==========================================

@login_required
def creerMembre(request):
    if request.method == 'POST':
        form = EmprunteurForm(request.POST)
        if form.is_valid():
            membre = form.save()  # Équivalent d'un INSERT INTO en base MySQL
            logger.info("Création du membre %s (ID : %s)", membre.nom, membre.id)
            return redirect('menuBibliothecaire')
    else:
        form = EmprunteurForm()
    return render(request, 'catalogue/bibliothecaire/creerMembre.html', {'form': form})


@login_required
def modifierMembre(request, membre_id):
    membre = get_object_or_404(Emprunteur, id=membre_id)
    if request.method == 'POST':
        # instance=membre met à jour ce membre au lieu d'en créer un nouveau
        form = EmprunteurModifierForm(request.POST, instance=membre)
        if form.is_valid():
            form.save()
            logger.info("Modification du membre %s (ID : %s)", membre.nom, membre.id)
            return redirect('menuBibliothecaire')
    else:
        # En GET, préremplit le formulaire avec les données actuelles du membre
        form = EmprunteurModifierForm(instance=membre)
    return render(request, 'catalogue/bibliothecaire/modifierMembre.html', {'form': form, 'membre': membre})


@login_required
def supprimerMembre(request, membre_id):
    membre = get_object_or_404(Emprunteur, id=membre_id)
    if request.method == 'POST':
        # Log avant delete() pour conserver l'ID réel dans le fichier de log
        logger.info("Suppression du membre %s (ID : %s)", membre.nom, membre.id)
        membre.delete()
        return redirect('menuBibliothecaire')
    return render(request, 'catalogue/bibliothecaire/supprimerMembre.html', {'membre': membre})


# ==========================================
# 3. GESTION DES MÉDIAS (Ajout & Suppression)
# ==========================================

# --- Ajout ---

@login_required
def ajouterMedia(request, form_class, titre):
    """Vue générique d'ajout utilisée par les 4 types de médias."""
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


# --- Suppression ---

@login_required
def supprimerMedia(request, model_class, media_id, type_media):
    """Vue générique de suppression utilisée par les 4 types de médias."""
    media = get_object_or_404(model_class, id=media_id)

    if request.method == 'POST':
        # Log avant delete() pour conserver l'ID réel dans le fichier de log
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


# ==========================================
# 4. EMPRUNTS ET RETOURS (Médias empruntables)
# ==========================================

# --- Emprunts ---

@login_required
def emprunterMedia(request, model_class, media_id):
    """Vue générique d'emprunt (Livres, DVD, CD uniquement)."""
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


# --- Retours ---

@login_required
def rendreMedia(request, model_class, media_id):
    """Vue générique de retour (Livres, DVD, CD uniquement)."""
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