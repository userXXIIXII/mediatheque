from datetime import date, timedelta

from django.db import models


# ==========================================
# 1. EMPRUNTEUR (Membres & règles d'emprunt)
# ==========================================

class Emprunteur(models.Model):
    """Représente un membre de la médiathèque pouvant emprunter des médias."""

    nom = models.CharField(max_length=150)
    bloque = models.BooleanField(default=False)

    def __str__(self):
        return self.nom

    def emprunts_en_cours(self):
        """Retourne la liste de tous les médias actuellement empruntés par ce membre."""
        livres = list(self.livre_set.all())
        dvds = list(self.dvd_set.all())
        cds = list(self.cd_set.all())
        return livres + dvds + cds

    def nombre_emprunts(self):
        """Compte le nombre total de médias empruntés en cours."""
        return len(self.emprunts_en_cours())

    def verifier_retards(self):
        """Bloque le membre s'il possède un média emprunté depuis plus de 7 jours."""
        limite = date.today() - timedelta(days=7)
        for media in self.emprunts_en_cours():
            if media.date_emprunt and media.date_emprunt < limite:
                self.bloque = True
                self.save()
                return True
        return False

    def peut_emprunter(self):
        """Vérifie si le membre est actif et sous la limite de 3 emprunts."""
        self.verifier_retards()
        if self.bloque:
            return False
        if self.nombre_emprunts() >= 3:
            return False
        return True


# ==========================================
# 2. MÉDIA NON EMPRUNTABLE
# ==========================================

class JeuDePlateau(models.Model):
    """Jeu de plateau consultable sur place uniquement (non empruntable)."""

    nom = models.CharField(max_length=150)
    createur = models.CharField(max_length=150)

    def __str__(self):
        return self.nom


# ==========================================
# 3. MÉDIAS EMPRUNTABLES (Classe mère)
# ==========================================

class Media(models.Model):
    """Classe abstraite regroupant les champs et la logique communs aux médias empruntables."""

    nom = models.CharField(max_length=150)
    date_emprunt = models.DateField(null=True, blank=True)
    disponible = models.BooleanField(default=True)
    emprunteur = models.ForeignKey(
        Emprunteur,
        on_delete=models.SET_NULL,  # Conserve le média si l'emprunteur est supprimé
        null=True,
        blank=True,
    )

    class Meta:
        # Modèle de base uniquement : aucune table 'Media' n'est créée en base
        abstract = True

    def __str__(self):
        return self.nom

    def emprunter(self, emprunteur):
        """Vérifie les règles métier puis enregistre l'emprunt en base."""
        if not self.disponible:
            raise ValueError("Ce média est déjà emprunté.")

        emprunteur.verifier_retards()
        if emprunteur.bloque:
            raise ValueError("Cet emprunteur est bloqué et ne peut pas emprunter.")

        if emprunteur.nombre_emprunts() >= 3:
            raise ValueError("Cet emprunteur a déjà atteint la limite de 3 emprunts.")

        self.emprunteur = emprunteur
        self.disponible = False
        self.date_emprunt = date.today()
        self.save()

    def rendre(self):
        """Réinitialise les champs d'emprunt pour rendre le média de nouveau disponible."""
        self.emprunteur = None
        self.disponible = True
        self.date_emprunt = None
        self.save()


# ==========================================
# 4. MÉDIAS EMPRUNTABLES (Classes filles)
# ==========================================

class Livre(Media):
    auteur = models.CharField(max_length=150)


class Dvd(Media):
    realisateur = models.CharField(max_length=150)


class Cd(Media):
    artiste = models.CharField(max_length=150)