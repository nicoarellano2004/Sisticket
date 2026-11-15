from django.urls import path
from . import views

urlpatterns = [
    path('', views.reporte_general, name='reporte_general'),
]