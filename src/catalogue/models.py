from django.db import models

# models.Model dit à DJango de tranformer cette classe en table MySQL
class Emprunteur(models.Model):
    nom = models.CharField(max_length=150)
    bloque = models.BooleanField(default=False)

# def __str__(self)... est une fonction qui dit à DJango d'afficher le nom de la personne dans le back-office
    def __str__(self):
        return self.nom

# CLASSE PAS EMPRUNTABLE
class JeuDePlateau(models.Model):
    nom = models.CharField(max_length=150)
    createur = models.CharField(max_length=150)

    def __str__(self):
        return self.nom

# LES MEDIAS EMPRUNTABLES

# CLASSE MERE MEDIA

class Media(models.Model):
    nom = models.CharField(max_length=150)
    date_emprunt = models.DateField(null=True, blank=True)
    disponible = models.BooleanField(default=True)

    # Relie ce média à un Emprunteur
    emprunteur = models.ForeignKey(
        Emprunteur,
        on_delete=models.SET_NULL, #en supprimant l'emprunteur, le livre n'est pas supprimé avec lui
        null=True,
        blank=True
    )

# Dit à Django que Media est juste un modèle de base pour partager les colonnes, ne crée pas de table Media dans MySQL
    class Meta:
        abstract = True

    def __str__(self):
        return self.nom

# CLASSES FILLES DE MEDIA

class Livre(Media):
    auteur = models.CharField(max_length=150)

class Dvd(Media):
    realisateur = models.CharField(max_length=150)

class Cd(Media):
    artiste = models.CharField(max_length=150)

