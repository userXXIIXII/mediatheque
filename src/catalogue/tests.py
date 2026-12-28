from django.test import TestCase
from datetime import date, timedelta
from .models import Emprunteur, Livre, Dvd, Cd, JeuDePlateau
from django.urls import reverse
from django.contrib.auth.models import User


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

class CreerMembreViewTest(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(username="biblio", password="password123")
        self.client.force_login(self.user)

    # Vérifier que la page s'affiche correctement quand on l'ouvre
    def test_get_affiche_le_formulaire(self):
        # Simule une visite sur l'URL dont le name est 'creerMembre'
        response = self.client.get(reverse('creerMembre'))
        #Vérifie que la page répond bien "200 OK" sans erreur
        self.assertEqual(response.status_code, 200)
        # Vérifie que Django a utilisé le bon template HTML
        self.assertTemplateUsed(response, 'catalogue/bibliothecaire/creerMembre.html')

    # Vérifier qu'un formulaire bien rempli crée le membre et redirige vers le menuBibliothecaire
    def test_post_valide_cree_un_membre_actif_et_redirige(self):
        # Simule l'envoi du formulaire avec le nom Alice
        response = self.client.post(reverse('creerMembre'), {'nom': 'Alice'})
        # Vérifie que l'utilisateur est redirigé vers le menu
        self.assertRedirects(response, reverse('menuBibliothecaire'))
        # Vérifie qu'il y a exactement 1 membre dans la base de données de test
        self.assertEqual(Emprunteur.objects.count(), 1)
        # Récupère ce premier membre enregistré en base
        membre = Emprunteur.objects.first()
        # Vérifie que son nom est Alice comme créé au debut du test
        self.assertEqual(membre.nom, 'Alice')
        # Vérifie que le membre est par défaut actif
        self.assertFalse(membre.bloque)

    # Vérifier qu'un formulaire vide ne crée rien en base -> POST invalide
    def test_post_invalide_ne_cree_pas_de_membre(self):
        # Simule l'envoi du formulaire vide
        response = self.client.post(reverse('creerMembre'), {'nom': ''})
        # Vérifie qu'on reste sur la page du formulaire avec le code 200 sans redirection
        self.assertEqual(response.status_code, 200)
        # Vérifie qu'aucun membre a été ajouté
        self.assertEqual(Emprunteur.objects.count(), 0)

class SupprimerMembreViewTest(TestCase):
    # Crée un membre directement en base de test
    def setUp(self):
        self.user = User.objects.create_user(username="biblio", password="password123")
        self.client.force_login(self.user)
        self.membre = Emprunteur.objects.create(nom="Sinatra")

   # Vérifie l'ouverture de la page de confirmation (GET) sans supprimer
    def test_get_affiche_confirmation_sans_supprimer(self):
        response = self.client.get(reverse('supprimerMembre', args=[self.membre.id]))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'catalogue/bibliothecaire/supprimerMembre.html')
        self.assertEqual(Emprunteur.objects.count(), 1)

    # Confirmer en POST supprime le membre et redirige
    def test_post_supprime_membre_et_redirige(self):
        response = self.client.post(reverse('supprimerMembre', args=[self.membre.id]))
        self.assertRedirects(response, reverse('menuBibliothecaire'))
        self.assertEqual(Emprunteur.objects.count(), 0)

    # un ID qui n'existe pas renvoie bien une 404
    def test_id_inexistant_renvoie_404(self):
        response = self.client.get(reverse('supprimerMembre', args=[999]))
        self.assertEqual(response.status_code, 404)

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
        response = self.client.post(reverse('modifierMembre', args=[self.membre.id]), {'nom': 'Django', 'bloque': True})
        self.membre.refresh_from_db()
        self.assertEqual(self.membre.nom, 'Django')
        self.assertTrue(self.membre.bloque)

    def test_id_inexistant_renvoie_404(self):
        response = self.client.get(reverse('modifierMembre', args=[999]))
        self.assertEqual(response.status_code, 404)

class AjouterMediaViewTest(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(username="biblio", password="password123")
        self.client.force_login(self.user)

    # afficher le formulaire d'ajout d'un livre (GET)
    def test_get_affiche_formulaire_livre(self):
        response = self.client.get(reverse('ajouterLivre'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'catalogue/bibliothecaire/ajouterMedia.html')
        self.assertContains(response, 'Ajouter un Livre')

    # créer un livre valide (POST)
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

    # créer un DVD valide (POST)
    def test_post_ajoute_dvd_et_redirige(self):
        response = self.client.post(
            reverse('ajouterDvd'),
            {'nom': 'Inception', 'realisateur': 'Christopher Nolan'},
        )
        self.assertRedirects(response, reverse('menuBibliothecaire'))
        self.assertEqual(Dvd.objects.count(), 1)

    # créer un CD valide (POST)
    def test_post_ajoute_cd_et_redirige(self):
        response = self.client.post(
            reverse('ajouterCd'),
            {'nom': 'Random Access Memories', 'artiste': 'Daft Punk'},
        )
        self.assertRedirects(response, reverse('menuBibliothecaire'))
        self.assertEqual(Cd.objects.count(), 1)

    # créer un jeu de plateau valide (POST)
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

    # GET affiche bien la page de confirmation sans supprimer

    def test_get_affiche_confirmation(self):
        response = self.client.get(reverse('supprimerLivre', args=[self.livre.id]))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'catalogue/bibliothecaire/supprimerMedia.html')
        self.assertContains(response, 'Dune')
        self.assertEqual(Livre.objects.count(), 1)

    # POST supprime chaque média et redirige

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

class EmprunterMediaViewTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="biblio", password="password123")
        self.client.force_login(self.user)
        self.membre = Emprunteur.objects.create(nom='Dupont', bloque=False)
        self.membre_bloque = Emprunteur.objects.create(nom='Martin', bloque=True)
        self.livre = Livre.objects.create(nom='Dune', auteur='Frank Herbert')
        self.dvd = Dvd.objects.create(nom='Inception', realisateur='Christopher Nolan')
        self.cd = Cd.objects.create(nom='RAM', artiste='Daft Punk')

    # GET affiche bien le formulaire d'emprunt
    def test_get_affiche_formulaire(self):
        response = self.client.get(reverse('emprunterLivre', args=[self.livre.id]))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'catalogue/bibliothecaire/emprunterMedia.html')
        self.assertContains(response, 'Dune')
        self.assertContains(response, 'Dupont')

    # POST valide emprunte le média et redirige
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

    # un membre bloqué ne peut pas emprunter (affiche l'erreur)
    def test_post_membre_bloque_affiche_erreur(self):
        response = self.client.post(
            reverse('emprunterLivre', args=[self.livre.id]),
            {'emprunteur': self.membre_bloque.id},
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "bloqué")
        self.livre.refresh_from_db()
        self.assertTrue(self.livre.disponible)

    # un média déjà emprunté renvoie une erreur
    def test_post_media_deja_emprunte_affiche_erreur(self):
        self.livre.emprunter(self.membre)
        response = self.client.post(
            reverse('emprunterLivre', args=[self.livre.id]),
            {'emprunteur': self.membre.id},
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "déjà emprunté")

    # un ID inexistant renvoie une 404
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

        # On emprunte les médias pour tester leur retour
        self.livre.emprunter(self.membre)
        self.dvd.emprunter(self.membre)
        self.cd.emprunter(self.membre)

    # GET affiche bien la page de confirmation sans rendre le média
    def test_get_affiche_confirmation(self):
        response = self.client.get(reverse('rendreLivre', args=[self.livre.id]))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'catalogue/bibliothecaire/rendreMedia.html')
        self.assertContains(response, 'Dune')
        self.assertContains(response, 'Dupont')
        self.livre.refresh_from_db()
        self.assertFalse(self.livre.disponible)

    # POST rend bien le livre et redirige
    def test_post_rend_livre_et_redirige(self):
        response = self.client.post(reverse('rendreLivre', args=[self.livre.id]))
        self.assertRedirects(response, reverse('menuBibliothecaire'))
        self.livre.refresh_from_db()
        self.assertTrue(self.livre.disponible)
        self.assertIsNone(self.livre.emprunteur)
        self.assertIsNone(self.livre.date_emprunt)

    # POST rend bien un DVD
    def test_post_rend_dvd_et_redirige(self):
        response = self.client.post(reverse('rendreDvd', args=[self.dvd.id]))
        self.assertRedirects(response, reverse('menuBibliothecaire'))
        self.dvd.refresh_from_db()
        self.assertTrue(self.dvd.disponible)
        self.assertIsNone(self.dvd.emprunteur)

    # POST rend bien un CD
    def test_post_rend_cd_et_redirige(self):
        response = self.client.post(reverse('rendreCd', args=[self.cd.id]))
        self.assertRedirects(response, reverse('menuBibliothecaire'))
        self.cd.refresh_from_db()
        self.assertTrue(self.cd.disponible)
        self.assertIsNone(self.cd.emprunteur)

    # un ID inexistant renvoie une 404
    def test_id_inexistant_renvoie_404(self):
        response = self.client.get(reverse('rendreLivre', args=[999]))
        self.assertEqual(response.status_code, 404)

class AuthentificationTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username="biblio_test",
            password="password123"
        )

    def test_acces_bibliothecaire_sans_connexion_redirige(self):
        # Un visiteur non connecté doit être redirigé vers /connexion/
        response = self.client.get(reverse("menuBibliothecaire"))
        self.assertEqual(response.status_code, 302)
        self.assertIn(reverse("connexion"), response.url)

    def test_connexion_identifiants_valides(self):
        # Un bibliothécaire avec de bons identifiants accède au menu
        response = self.client.post(
            reverse("connexion"),
            {"username": "biblio_test", "password": "password123"},
            follow=True,
        )
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "catalogue/bibliothecaire/menuBibliothecaire.html")

    def test_deconnexion(self):
        # La déconnexion redirige vers la page de connexion
        self.client.force_login(self.user)
        response = self.client.post(reverse("deconnexion"))
        self.assertRedirects(response, reverse("connexion"))