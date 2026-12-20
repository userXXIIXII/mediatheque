from django.db import models
from datetime import date, timedelta

# models.Model dit à Django de transformer cette classe en table MySQL
class Emprunteur(models.Model):
    nom = models.CharField(max_length=150)
    bloque = models.BooleanField(default=False)

    # def __str__(self)... dit à Django d'afficher le nom de la personne dans le back-office
    def __str__(self):
        return self.nom

    # Fonction qui récupère les médias déjà empruntés par cet emprunteur (self)

    def emprunts_en_cours(self):
        livres = list(self.livre_set.all())
        dvds = list(self.dvd_set.all())
        cds = list(self.cd_set.all())
        return livres + dvds + cds

    # Fonction qui compte le nombre de médias empruntés

    def nombre_emprunts(self):
        # len() => fonction pour compter le nombre d'éléments dans une liste
        return len(self.emprunts_en_cours())

    # Fonction qui vérifie si un média est emprunté depuis plus de 7 jours

    def verifier_retards(self):
        limite = date.today() - timedelta(days=7)
        for media in self.emprunts_en_cours():
            if media.date_emprunt and media.date_emprunt < limite:
                self.bloque = True
                self.save()
                return True
        return False

    # Fonction qui vérifie qu'un emprunteur peut emprunter

    def peut_emprunter(self):
        self.verifier_retards()
        if self.bloque:
            return False
        if self.nombre_emprunts() >= 3:
            return False
        return True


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
        on_delete=models.SET_NULL,  # en supprimant l'emprunteur, le livre n'est pas supprimé avec lui
        null=True,
        blank=True
    )

    # Dit à Django que Media est juste un modèle de base pour partager les colonnes, ne crée pas de table Media dans MySQL
    class Meta:
        abstract = True

    def __str__(self):
        return self.nom

    # Fonction pour emprunter un média

    # Dès que emprunter() est appelée sur un Livre, Cd ou Dvd, elle vérifie la disponibilité puis remplit les 3 champs et sauvegarde.
    def emprunter(self, emprunteur):
        if not self.disponible:
            raise ValueError("Ce média est déjà emprunté.")

        # Vérifie si l'emprunteur a un retard
        emprunteur.verifier_retards()
        if emprunteur.bloque:
            raise ValueError("Cet emprunteur est bloqué et ne peut pas emprunter.")

        # Vérifie si l'emprunteur a dèjà 3 médias
        if emprunteur.nombre_emprunts() >= 3:
            raise ValueError("Cet emprunteur a déjà atteint la limite de 3 emprunts.")

        # Les 3 champs remplis après vérification, met à jour la fiche du média (self) dans la table SQL
        self.emprunteur = emprunteur
        self.disponible = False
        self.date_emprunt = date.today()
        self.save()

    # Fonction pour rendre un média

    def rendre(self):
        self.emprunteur = None
        self.disponible = True
        self.date_emprunt = None
        self.save()


# CLASSES FILLES DE MEDIA
class Livre(Media):
    auteur = models.CharField(max_length=150)


class Dvd(Media):
    realisateur = models.CharField(max_length=150)


class Cd(Media):
    artiste = models.CharField(max_length=150)