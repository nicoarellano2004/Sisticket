from django.urls import path
from . import views

urlpatterns = [
    path('', views.lista_historiales, name='listar_historiales'),
]