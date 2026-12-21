from django.urls import path
from . import views

urlpatterns = [
    path('', views.catalogue_membre, name="catalogue_membre"),
]