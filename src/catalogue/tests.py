from django.test import TestCase
from datetime import date, timedelta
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

    def test_emprunter_et_rendre_via_methode(self):
        # On emprunte self.livre puis vérifie que 3 champs sont mis à jour correctement
        self.livre.emprunter(self.emprunteur)
        self.assertFalse(self.livre.disponible)
        self.assertEqual(self.livre.emprunteur, self.emprunteur)
        self.assertEqual(self.livre.date_emprunt, date.today())

        # On vérifie la même chose à l'inverse
        self.livre.rendre()
        self.assertTrue(self.livre.disponible)
        self.assertIsNone(self.livre.emprunteur)
        self.assertIsNone(self.livre.date_emprunt)

    def test_limite_trois_emprunts(self):
        # On emprunte 3 médias différents (livre, DVD, CD)
        self.livre.emprunter(self.emprunteur)
        self.dvd.emprunter(self.emprunteur)
        self.cd.emprunter(self.emprunteur)

        # Un 4e média doit lever une ValueError
        livre2 = Livre.objects.create(nom="Dune", auteur="Frank Herbert")
        with self.assertRaises(ValueError):
            livre2.emprunter(self.emprunteur)

    def test_media_deja_emprunte(self):
        # On crée un 2ème emprunteur
        autre = Emprunteur.objects.create(nom="Bob")
        # Le premier emprunteur prend self.livre (donc le livre passe à disponible = False)
        self.livre.emprunter(self.emprunteur)

        # On essaie de prêter ce même livre à Bob, if not self.disponible se déclenche dans emprunter() et une ValueError est levée, attrapée par assertRaises
        with self.assertRaises(ValueError):
            self.livre.emprunter(autre)

    def test_blocage_si_retard(self):
        # On simule un livre emprunté il y a 8 jours
        self.livre.emprunteur = self.emprunteur
        self.livre.disponible = False
        self.livre.date_emprunt = date.today() - timedelta(days=8)
        self.livre.save()

        # L'emprunt d'un autre média doit détecter le retard, lever ValueError et bloquer le compte
        with self.assertRaises(ValueError):
            self.dvd.emprunter(self.emprunteur)
        self.assertTrue(self.emprunteur.bloque)