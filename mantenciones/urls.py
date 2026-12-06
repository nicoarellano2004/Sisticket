from django.urls import path
from . import views

urlpatterns = [
    path('', views.lista_mantenciones, name='listar_mantenciones'),
    path('crear/', views.crear_mantencion, name='crear_mantencion'),
    path('editar/<int:pk>/', views.editar_mantencion, name='editar_mantencion'),
    path('desactivar/<int:pk>/', views.desactivar_mantencion, name='desactivar_mantencion'),
    path('documentacion-final/<int:pk>/', views.documentacion_final_mantencion, name='documentacion_final_mantencion'),
]