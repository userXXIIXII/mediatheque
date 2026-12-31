# Médiathèque Projet

Application web de gestion de médiathèque développée avec Django. Elle permet aux visiteurs de consulter le catalogue et aux bibliothécaires authentifiés de gérer les membres, les médias et les emprunts.

## Fonctionnalités

### Espace public (Membre)
Consultation libre sans connexion de l'ensemble du catalogue : Livres, DVD, CD et Jeux de plateau, avec affichage de leur disponibilité.

### Espace Bibliothécaire (authentification requise)
- Authentification : connexion et déconnexion sécurisées (formulaire POST protégé par CSRF).
- Membres : création, modification (nom et statut actif/bloqué) et suppression.
- Médias : ajout et suppression de Livres, DVD, CD et Jeux de plateau.
- Emprunts et retours : gestion des emprunts pour les Livres, DVD et CD (les jeux de plateau sont consultables sur place uniquement).
- Règles métier : limite de 3 emprunts simultanés par membre, blocage automatique en cas de retard supérieur à 7 jours, impossibilité d'emprunter un média déjà emprunté ou avec un compte bloqué.
- Logs : enregistrement des actions principales et des refus d'emprunt dans la console et dans `src/mediatheque.log` (ignoré par Git).

## Stack technique

- Python 3.12
- Django
- Base de données SQLite / MySQL
- Tests unitaires avec `django.test.TestCase`
- Git / GitHub

## Installation et lancement

### 1. Cloner le dépôt
git clone https://github.com/userXXIIXII/mediatheque
cd mediatheque_project

### 2. Créer et activer l'environnement virtuel
python -m venv env
.\env\Scripts\Activate.ps1

### 3. Installer Django
pip install django

### 4. Migrations et création du compte bibliothécaire
cd src
python manage.py makemigrations
python manage.py migrate
python manage.py createsuperuser

### 5. Lancer le serveur
python manage.py runserver

Accès :
- Espace public (Espace par default): http://127.0.0.1:8000/
- Espace bibliothécaire (Espace accessible via l'authentification): http://127.0.0.1:8000/bibliothecaire/ 

## Lancer les tests

Depuis le dossier `src/` avec l'environnement virtuel activé :
python manage.py check
python manage.py test -v 2

## Logs

Les logs sont enregistrés dans la console Django et dans le fichier `src/mediatheque.log` (généré automatiquement et exclu du suivi Git via `.gitignore`).
