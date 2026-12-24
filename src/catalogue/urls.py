from django.urls import path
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
]