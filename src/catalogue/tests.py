from datetime import date, timedelta

from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from .models import Cd, Dvd, Emprunteur, JeuDePlateau, Livre


# ==========================================
# 1. TESTS DES MODÈLES & RÈGLES MÉTIER
# ==========================================

class CatalogueModelsTest(TestCase):

    def setUp(self):
        # Préparation de données propres dans une base temporaire isolée avant chaque test
        self.emprunteur = Emprunteur.objects.create(nom="Aarin Deb")
        self.livre = Livre.objects.create(nom="Hunger Games", auteur="Suzanne Collins")
        self.dvd = Dvd.objects.create(nom="Avenger: Doomsday", realisateur="Anthony et Joe Russo")
        self.cd = Cd.objects.create(nom="A Night at the Opera", artiste="Queen")
        self.jeu = JeuDePlateau.objects.create(nom="Monopoly", createur="Elizabeth Magie")

    def test_creation_et_valeurs_par_defaut(self):
        """Vérifie que chaque modèle enregistre bien ses champs et valeurs par défaut."""
        self.assertFalse(self.emprunteur.bloque)
        self.assertEqual(self.livre.nom, "Hunger Games")
        self.assertTrue(self.livre.disponible)
        self.assertEqual(self.dvd.realisateur, "Anthony et Joe Russo")
        self.assertEqual(self.cd.artiste, "Queen")
        self.assertEqual(self.jeu.createur, "Elizabeth Magie")

    def test_emprunt_media(self):
        """Vérifie qu'on peut associer un média à un emprunteur et enregistrer en base."""
        self.livre.emprunteur = self.emprunteur
        self.livre.disponible = False
        self.livre.date_emprunt = date.today()
        self.livre.save()

        # On relit le livre depuis la base pour être sûr que c'est sauvegardé
        livre_en_base = Livre.objects.get(id=self.livre.id)
        self.assertEqual(livre_en_base.emprunteur.nom, "Aarin Deb")
        self.assertFalse(livre_en_base.disponible)
        self.assertEqual(livre_en_base.date_emprunt, date.today())

    def test_emprunter_et_rendre_via_methode(self):
        """Vérifie la mise à jour des 3 champs lors d'un emprunt puis d'un retour."""
        self.livre.emprunter(self.emprunteur)
        self.assertFalse(self.livre.disponible)
        self.assertEqual(self.livre.emprunteur, self.emprunteur)
        self.assertEqual(self.livre.date_emprunt, date.today())

        self.livre.rendre()
        self.assertTrue(self.livre.disponible)
        self.assertIsNone(self.livre.emprunteur)
        self.assertIsNone(self.livre.date_emprunt)

    def test_limite_trois_emprunts(self):
        """Vérifie qu'un 4e emprunt simultané lève une ValueError."""
        self.livre.emprunter(self.emprunteur)
        self.dvd.emprunter(self.emprunteur)
        self.cd.emprunter(self.emprunteur)

        livre2 = Livre.objects.create(nom="Dune", auteur="Frank Herbert")
        with self.assertRaises(ValueError):
            livre2.emprunter(self.emprunteur)

    def test_media_deja_emprunte(self):
        """Vérifie qu'on ne peut pas emprunter un média déjà emprunté."""
        autre = Emprunteur.objects.create(nom="Bob")
        self.livre.emprunter(self.emprunteur)

        with self.assertRaises(ValueError):
            self.livre.emprunter(autre)

    def test_blocage_si_retard(self):
        """Vérifie qu'un retard supérieur à 7 jours bloque le compte et refuse l'emprunt."""
        self.livre.emprunteur = self.emprunteur
        self.livre.disponible = False
        self.livre.date_emprunt = date.today() - timedelta(days=8)
        self.livre.save()

        with self.assertRaises(ValueError):
            self.dvd.emprunter(self.emprunteur)
        self.assertTrue(self.emprunteur.bloque)


# ==========================================
# 2. TESTS DES VUES : GESTION DES MEMBRES
# ==========================================

class CreerMembreViewTest(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(username="biblio", password="password123")
        self.client.force_login(self.user)

    def test_get_affiche_le_formulaire(self):
        response = self.client.get(reverse('creerMembre'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'catalogue/bibliothecaire/creerMembre.html')

    def test_post_valide_cree_un_membre_actif_et_redirige(self):
        response = self.client.post(reverse('creerMembre'), {'nom': 'Alice'})
        self.assertRedirects(response, reverse('menuBibliothecaire'))
        self.assertEqual(Emprunteur.objects.count(), 1)

        membre = Emprunteur.objects.first()
        self.assertEqual(membre.nom, 'Alice')
        self.assertFalse(membre.bloque)

    def test_post_invalide_ne_cree_pas_de_membre(self):
        response = self.client.post(reverse('creerMembre'), {'nom': ''})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(Emprunteur.objects.count(), 0)


class ModifierMembreViewTest(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(username="biblio", password="password123")
        self.client.force_login(self.user)
        self.membre = Emprunteur.objects.create(nom="Sinatra")

    def test_get_affiche_formulaire_prerempli(self):
        response = self.client.get(reverse('modifierMembre', args=[self.membre.id]))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'catalogue/bibliothecaire/modifierMembre.html')
        self.assertContains(response, 'Sinatra')

    def test_post_modifie_membre_et_redirige(self):
        response = self.client.post(
            reverse('modifierMembre', args=[self.membre.id]),
            {'nom': 'Django', 'bloque': True},
        )
        self.assertRedirects(response, reverse('menuBibliothecaire'))
        self.membre.refresh_from_db()
        self.assertEqual(self.membre.nom, 'Django')
        self.assertTrue(self.membre.bloque)

    def test_id_inexistant_renvoie_404(self):
        response = self.client.get(reverse('modifierMembre', args=[999]))
        self.assertEqual(response.status_code, 404)


class SupprimerMembreViewTest(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(username="biblio", password="password123")
        self.client.force_login(self.user)
        self.membre = Emprunteur.objects.create(nom="Sinatra")

    def test_get_affiche_confirmation_sans_supprimer(self):
        response = self.client.get(reverse('supprimerMembre', args=[self.membre.id]))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'catalogue/bibliothecaire/supprimerMembre.html')
        self.assertEqual(Emprunteur.objects.count(), 1)

    def test_post_supprime_membre_et_redirige(self):
        response = self.client.post(reverse('supprimerMembre', args=[self.membre.id]))
        self.assertRedirects(response, reverse('menuBibliothecaire'))
        self.assertEqual(Emprunteur.objects.count(), 0)

    def test_id_inexistant_renvoie_404(self):
        response = self.client.get(reverse('supprimerMembre', args=[999]))
        self.assertEqual(response.status_code, 404)


# ==========================================
# 3. TESTS DES VUES : GESTION DES MÉDIAS
# ==========================================

class AjouterMediaViewTest(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(username="biblio", password="password123")
        self.client.force_login(self.user)

    def test_get_affiche_formulaire_livre(self):
        response = self.client.get(reverse('ajouterLivre'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'catalogue/bibliothecaire/ajouterMedia.html')
        self.assertContains(response, 'Ajouter un Livre')

    def test_post_ajoute_livre_et_redirige(self):
        response = self.client.post(
            reverse('ajouterLivre'),
            {'nom': 'Dune', 'auteur': 'Frank Herbert'},
        )
        self.assertRedirects(response, reverse('menuBibliothecaire'))
        self.assertEqual(Livre.objects.count(), 1)
        livre = Livre.objects.first()
        self.assertEqual(livre.nom, 'Dune')
        self.assertEqual(livre.auteur, 'Frank Herbert')
        self.assertTrue(livre.disponible)

    def test_post_ajoute_dvd_et_redirige(self):
        response = self.client.post(
            reverse('ajouterDvd'),
            {'nom': 'Inception', 'realisateur': 'Christopher Nolan'},
        )
        self.assertRedirects(response, reverse('menuBibliothecaire'))
        self.assertEqual(Dvd.objects.count(), 1)

    def test_post_ajoute_cd_et_redirige(self):
        response = self.client.post(
            reverse('ajouterCd'),
            {'nom': 'Random Access Memories', 'artiste': 'Daft Punk'},
        )
        self.assertRedirects(response, reverse('menuBibliothecaire'))
        self.assertEqual(Cd.objects.count(), 1)

    def test_post_ajoute_jeu_et_redirige(self):
        response = self.client.post(
            reverse('ajouterJeu'),
            {'nom': 'Catan', 'createur': 'Klaus Teuber'},
        )
        self.assertRedirects(response, reverse('menuBibliothecaire'))
        self.assertEqual(JeuDePlateau.objects.count(), 1)


class SupprimerMediaViewTest(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(username="biblio", password="password123")
        self.client.force_login(self.user)
        self.livre = Livre.objects.create(nom='Dune', auteur='Frank Herbert')
        self.dvd = Dvd.objects.create(nom='Inception', realisateur='Christopher Nolan')
        self.cd = Cd.objects.create(nom='Random Access Memories', artiste='Daft Punk')
        self.jeu = JeuDePlateau.objects.create(nom='Catan', createur='Klaus Teuber')

    def test_get_affiche_confirmation(self):
        response = self.client.get(reverse('supprimerLivre', args=[self.livre.id]))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'catalogue/bibliothecaire/supprimerMedia.html')
        self.assertContains(response, 'Dune')
        self.assertEqual(Livre.objects.count(), 1)

    def test_post_supprime_livre_et_redirige(self):
        response = self.client.post(reverse('supprimerLivre', args=[self.livre.id]))
        self.assertRedirects(response, reverse('menuBibliothecaire'))
        self.assertEqual(Livre.objects.count(), 0)

    def test_post_supprime_dvd_et_redirige(self):
        response = self.client.post(reverse('supprimerDvd', args=[self.dvd.id]))
        self.assertRedirects(response, reverse('menuBibliothecaire'))
        self.assertEqual(Dvd.objects.count(), 0)

    def test_post_supprime_cd_et_redirige(self):
        response = self.client.post(reverse('supprimerCd', args=[self.cd.id]))
        self.assertRedirects(response, reverse('menuBibliothecaire'))
        self.assertEqual(Cd.objects.count(), 0)

    def test_post_supprime_jeu_et_redirige(self):
        response = self.client.post(reverse('supprimerJeu', args=[self.jeu.id]))
        self.assertRedirects(response, reverse('menuBibliothecaire'))
        self.assertEqual(JeuDePlateau.objects.count(), 0)

    def test_id_inexistant_renvoie_404(self):
        response = self.client.get(reverse('supprimerLivre', args=[999]))
        self.assertEqual(response.status_code, 404)


# ==========================================
# 4. TESTS DES VUES : EMPRUNTS ET RETOURS
# ==========================================

class EmprunterMediaViewTest(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(username="biblio", password="password123")
        self.client.force_login(self.user)
        self.membre = Emprunteur.objects.create(nom='Dupont', bloque=False)
        self.membre_bloque = Emprunteur.objects.create(nom='Martin', bloque=True)
        self.livre = Livre.objects.create(nom='Dune', auteur='Frank Herbert')
        self.dvd = Dvd.objects.create(nom='Inception', realisateur='Christopher Nolan')
        self.cd = Cd.objects.create(nom='RAM', artiste='Daft Punk')

    def test_get_affiche_formulaire(self):
        response = self.client.get(reverse('emprunterLivre', args=[self.livre.id]))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'catalogue/bibliothecaire/emprunterMedia.html')
        self.assertContains(response, 'Dune')
        self.assertContains(response, 'Dupont')

    def test_post_emprunte_livre_et_redirige(self):
        response = self.client.post(
            reverse('emprunterLivre', args=[self.livre.id]),
            {'emprunteur': self.membre.id},
        )
        self.assertRedirects(response, reverse('menuBibliothecaire'))
        self.livre.refresh_from_db()
        self.assertFalse(self.livre.disponible)
        self.assertEqual(self.livre.emprunteur, self.membre)
        self.assertIsNotNone(self.livre.date_emprunt)

    def test_post_membre_bloque_affiche_erreur(self):
        response = self.client.post(
            reverse('emprunterLivre', args=[self.livre.id]),
            {'emprunteur': self.membre_bloque.id},
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "bloqué")
        self.livre.refresh_from_db()
        self.assertTrue(self.livre.disponible)

    def test_post_media_deja_emprunte_affiche_erreur(self):
        self.livre.emprunter(self.membre)
        response = self.client.post(
            reverse('emprunterLivre', args=[self.livre.id]),
            {'emprunteur': self.membre.id},
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "déjà emprunté")

    def test_id_inexistant_renvoie_404(self):
        response = self.client.get(reverse('emprunterLivre', args=[999]))
        self.assertEqual(response.status_code, 404)


class RendreMediaViewTest(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(username="biblio", password="password123")
        self.client.force_login(self.user)
        self.membre = Emprunteur.objects.create(nom='Dupont', bloque=False)
        self.livre = Livre.objects.create(nom='Dune', auteur='Frank Herbert')
        self.dvd = Dvd.objects.create(nom='Inception', realisateur='Christopher Nolan')
        self.cd = Cd.objects.create(nom='RAM', artiste='Daft Punk')

        # On emprunte les médias pour pouvoir tester leur retour
        self.livre.emprunter(self.membre)
        self.dvd.emprunter(self.membre)
        self.cd.emprunter(self.membre)

    def test_get_affiche_confirmation(self):
        response = self.client.get(reverse('rendreLivre', args=[self.livre.id]))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'catalogue/bibliothecaire/rendreMedia.html')
        self.assertContains(response, 'Dune')
        self.assertContains(response, 'Dupont')
        self.livre.refresh_from_db()
        self.assertFalse(self.livre.disponible)

    def test_post_rend_livre_et_redirige(self):
        response = self.client.post(reverse('rendreLivre', args=[self.livre.id]))
        self.assertRedirects(response, reverse('menuBibliothecaire'))
        self.livre.refresh_from_db()
        self.assertTrue(self.livre.disponible)
        self.assertIsNone(self.livre.emprunteur)
        self.assertIsNone(self.livre.date_emprunt)

    def test_post_rend_dvd_et_redirige(self):
        response = self.client.post(reverse('rendreDvd', args=[self.dvd.id]))
        self.assertRedirects(response, reverse('menuBibliothecaire'))
        self.dvd.refresh_from_db()
        self.assertTrue(self.dvd.disponible)
        self.assertIsNone(self.dvd.emprunteur)

    def test_post_rend_cd_et_redirige(self):
        response = self.client.post(reverse('rendreCd', args=[self.cd.id]))
        self.assertRedirects(response, reverse('menuBibliothecaire'))
        self.cd.refresh_from_db()
        self.assertTrue(self.cd.disponible)
        self.assertIsNone(self.cd.emprunteur)

    def test_id_inexistant_renvoie_404(self):
        response = self.client.get(reverse('rendreLivre', args=[999]))
        self.assertEqual(response.status_code, 404)


# ==========================================
# 5. TESTS D'AUTHENTIFICATION
# ==========================================

class AuthentificationTest(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username="biblio_test",
            password="password123",
        )

    def test_acces_bibliothecaire_sans_connexion_redirige(self):
        """Un visiteur non connecté doit être redirigé vers /connexion/."""
        response = self.client.get(reverse("menuBibliothecaire"))
        self.assertEqual(response.status_code, 302)
        self.assertIn(reverse("connexion"), response.url)

    def test_connexion_identifiants_valides(self):
        """Un bibliothécaire avec de bons identifiants accède au menu."""
        response = self.client.post(
            reverse("connexion"),
            {"username": "biblio_test", "password": "password123"},
            follow=True,
        )
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "catalogue/bibliothecaire/menuBibliothecaire.html")

    def test_deconnexion(self):
        """La déconnexion redirige vers la page de connexion."""
        self.client.force_login(self.user)
        response = self.client.post(reverse("deconnexion"))
        self.assertRedirects(response, reverse("connexion"))