from django.urls import path
from . import views

urlpatterns = [
    path('adjuntar_evidencia/', views.adjuntar_evidencia, name='adjuntar_evidencia'),
]