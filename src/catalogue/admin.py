from django.contrib import admin
from .models import Emprunteur, Livre, Dvd, Cd, JeuDePlateau

# Chaque ligne dit à DJango d'afficher la table correspondante dans le panneau d'admin
admin.site.register(Emprunteur)
admin.site.register(Livre)
admin.site.register(Dvd)
admin.site.register(Cd)
admin.site.register(JeuDePlateau)

