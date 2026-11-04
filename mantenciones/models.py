from django.db import models
from django.conf import settings

# Create your models here.
class mantencion(models.Model):
    idmantencion = models.AutoField(primary_key=True)
    idticket = models.ForeignKey('tickets.ticket', on_delete=models.RESTRICT, null=True, blank=True, db_column='idticket')
    titulo = models.CharField(max_length=200)
    descripcion = models.TextField(max_length=1000)
    prioridad = models.CharField(max_length=20, default='Media')
    estado = models.CharField(max_length=20, default='Abierto')
    observaciones = models.TextField(max_length=1000, null=True, blank=True)
    fechainicio = models.DateTimeField(null=True, blank=True)
    fechatermino = models.DateTimeField(null=True, blank=True)
    usuario = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, related_name='mantenciones', null=True, blank=True)

    class Meta:
        db_table = 'mantencion'
        managed = True
        default_permissions = ('add', 'change', 'delete', 'view')

    def __str__(self):
        return self.descripcion