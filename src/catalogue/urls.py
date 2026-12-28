from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    path('', views.menuMembre, name="menuMembre"),
    path('bibliothecaire/', views.menuBibliothecaire, name="menuBibliothecaire"),

    path("bibliothecaire/membres/creer/", views.creerMembre, name="creerMembre"),
    path('bibliothecaire/membres/<int:membre_id>/supprimer/', views.supprimerMembre, name="supprimerMembre"),
    path('bibliothecaire/membres/<int:membre_id>/modifier/', views.modifierMembre, name="modifierMembre"),

    path("bibliothecaire/medias/livre/ajouter/", views.ajouterLivre, name="ajouterLivre"),
    path("bibliothecaire/medias/dvd/ajouter/", views.ajouterDvd, name="ajouterDvd"),
    path("bibliothecaire/medias/cd/ajouter/", views.ajouterCd, name="ajouterCd"),
    path("bibliothecaire/medias/jeu/ajouter/", views.ajouterJeu, name="ajouterJeu"),

    path("bibliothecaire/medias/livre/<int:media_id>/supprimer/", views.supprimerLivre, name="supprimerLivre"),
    path("bibliothecaire/medias/dvd/<int:media_id>/supprimer/", views.supprimerDvd, name="supprimerDvd"),
    path("bibliothecaire/medias/cd/<int:media_id>/supprimer/", views.supprimerCd, name="supprimerCd"),
    path("bibliothecaire/medias/jeu/<int:media_id>/supprimer/", views.supprimerJeu, name="supprimerJeu"),

    path("bibliothecaire/medias/livre/<int:media_id>/emprunter/", views.emprunterLivre, name="emprunterLivre"),
    path("bibliothecaire/medias/dvd/<int:media_id>/emprunter/", views.emprunterDvd, name="emprunterDvd"),
    path("bibliothecaire/medias/cd/<int:media_id>/emprunter/", views.emprunterCd, name="emprunterCd"),

    path("bibliothecaire/medias/livre/<int:media_id>/rendre/", views.rendreLivre, name="rendreLivre"),
    path("bibliothecaire/medias/dvd/<int:media_id>/rendre/", views.rendreDvd, name="rendreDvd"),
    path("bibliothecaire/medias/cd/<int:media_id>/rendre/", views.rendreCd, name="rendreCd"),

    path("connexion/", auth_views.LoginView.as_view(template_name="catalogue/connexion.html"), name="connexion"),
    path("deconnexion/", auth_views.LogoutView.as_view(), name="deconnexion"),
]