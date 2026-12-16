from django.test import TestCase
from datetime import date
from .models import Emprunteur, Livre, Dvd, Cd, JeuDePlateau

class CatalogueModelsTest(TestCase):

#setUp(self) est la mise en place, avant chaque test Django crée des fausses données propres dans une base de données temporaire isolée
    def setUp(self):
        # Préparation des données de test avant chaque vérification
        self.emprunteur = Emprunteur.objects.create(nom="Aarin Deb")
        self.livre = Livre.objects.create(nom="Hunger Games", auteur="Suzanne Collins")
        self.dvd = Dvd.objects.create(nom="Avenger: Doomsday", realisateur="Anthony et Joe Russo")
        self.cd = Cd.objects.create(nom="A Night at the Opera", artiste="Queen")
        self.jeu = JeuDePlateau.objects.create(nom="Monopoly", createur="Elizabeth Magie")

#test_... fonction qui vérifie un comportement précis avec self.assert, self.assertTrue...
    def test_creation_et_valeurs_par_defaut(self):
        # Vérifie que chaque modèle enregistre bien ses champs et valeurs par défaut
        self.assertFalse(self.emprunteur.bloque)
        self.assertEqual(self.livre.nom, "Hunger Games")
        self.assertTrue(self.livre.disponible)
        self.assertEqual(self.dvd.realisateur, "Anthony et Joe Russo")
        self.assertEqual(self.cd.artiste, "Queen")
        self.assertEqual(self.jeu.createur, "Elizabeth Magie")

    def test_emprunt_media(self):
        # Vérifie qu'on peut associer un média à un emprunteur et enregistrer en base
        self.livre.emprunteur = self.emprunteur
        self.livre.disponible = False
        self.livre.date_emprunt = date.today()
        self.livre.save()

        # On relit le livre depuis la base de données pour être sûr que c'est sauvegardé
        livre_en_base = Livre.objects.get(id=self.livre.id)
        self.assertEqual(livre_en_base.emprunteur.nom, "Aarin Deb")
        self.assertFalse(livre_en_base.disponible)
        self.assertEqual(livre_en_base.date_emprunt, date.today())