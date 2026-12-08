from django.db import models
from django.utils import timezone
from django.conf import settings


class ticket(models.Model):
    idticket = models.AutoField(primary_key=True)
    titulo = models.CharField(max_length=200)
    descripcion = models.TextField(max_length=1000)
    prioridad = models.CharField(max_length=20, default='Media')
    estado = models.CharField(max_length=20, default='Abierto')
    fechacreacion = models.DateTimeField(auto_now_add=True)
    usuario = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, related_name='tickets', null=True, blank=True)
    
    class Meta:
        db_table = 'ticket'
        managed = True
        default_permissions = ('add', 'change', 'delete', 'view')

    def registrar_historial(self, accion, detalle, usuario=None):
        from historiales.models import historial
        return historial.objects.create(
            idticket=self,
            accion=accion,
            detalle=detalle,
            usuario=usuario,
        )

    def eliminar_logico(self, usuario=None):
        if self.estado != 'Cancelado':
            self.estado = 'Cancelado'
            self.save(update_fields=['estado'])
            detalle = f'Ticket "{self.titulo}" cancelado.'
            if usuario:
                self.registrar_historial('Cancelado', detalle, usuario)
        return self

    def __str__(self):
        return self.titulo

class ticketimagenes(models.Model):
    idticketimagenes = models.AutoField(primary_key=True)
    idticket = models.ForeignKey('tickets.ticket', on_delete=models.RESTRICT, null=True, blank=True, db_column='idticket')
    rutaarchivo = models.ImageField(upload_to='', max_length=200, null=True, blank=True)
    fecharegistro = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'ticketimagenes'
        managed = True

    def __str__(self):
        return f"Imagen del ticket {self.idticket.titulo} - {self.rutaarchivo}"