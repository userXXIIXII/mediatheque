# Médiathèque Project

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
- Django 6.1.4
- Base de données SQLite (incluse avec Python, aucune installation ni création manuelle requise)
- Tests unitaires avec `django.test.TestCase`
- Git / GitHub

## Installation et lancement (sans prérequis)

### 0. Prérequis système
Avoir Python 3.12+ (cocher "Add python.exe to PATH" sous Windows) et Git installés sur la machine.

### 1. Cloner le dépôt
git clone https://github.com/userXXIIXII/mediatheque
cd mediatheque

### 2. Créer et activer l'environnement virtuel
Windows (PowerShell) :
python -m venv env
.\env\Scripts\Activate.ps1

Windows (CMD) :
python -m venv env
env\Scripts\activate.bat

macOS / Linux :
python3 -m venv env
source env/bin/activate

### 3. Installer les dépendances
pip install -r requirements.txt

### 4. Créer la base de données SQLite et le compte bibliothécaire
cd src
python manage.py migrate
python manage.py createsuperuser

La base de données `src/db.sqlite3` est créée et configurée automatiquement par la commande `migrate`. Suivez les instructions à l'écran pour créer le compte bibliothécaire (identifiant et mot de passe).

> **Note sur la sécurité et le choix de SQLite :** Le projet utilise SQLite afin de garantir un lancement immédiat 
> depuis n'importe quelle machine sans prérequis (aucun serveur MySQL ou WampServer à installer ni base à créer manuellement). 
> SQLite ne gérant pas d'utilisateur/mot de passe au niveau du serveur de base de données, la sécurité d'accès et 
> de modification des données est assurée au niveau applicatif par l'authentification Django (`@login_required`, 
> mots de passe hachés et protection CSRF).

### 5. Lancer le serveur
python manage.py runserver

Accès :
- Espace public (par défaut) : http://127.0.0.1:8000/
- Espace bibliothécaire (authentification requise) : http://127.0.0.1:8000/bibliothecaire/

## Lancer les tests

Depuis le dossier `src/` avec l'environnement virtuel activé :
python manage.py check
python manage.py test -v 2

## Logs

Les logs sont enregistrés dans la console Django et dans le fichier `src/mediatheque.log` (généré automatiquement et exclu du suivi Git via `.gitignore`).