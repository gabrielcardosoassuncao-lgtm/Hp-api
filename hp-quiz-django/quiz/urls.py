from django.urls import path

from . import views

urlpatterns = [
    path("", views.home, name="home"),  # PÁGINA PRINCIPAL
    path("iniciar/", views.iniciar, name="iniciar"),
    path("jogar/", views.jogar, name="jogar"),
    path("resultado/", views.resultado, name="resultado"),
    path("sobre/", views.sobre, name="sobre"),
]
