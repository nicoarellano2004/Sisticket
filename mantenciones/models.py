from django.db import models
from django.conf import settings
from django.utils import timezone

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
    usuario = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, related_name='mantenciones_creadas', null=True, blank=True)

    class Meta:
        db_table = 'mantencion'
        managed = True
        default_permissions = ('add', 'change', 'delete', 'view')

    def registrar_historial(self, accion, detalle, usuario=None):
        from historiales.models import historial
        return historial.objects.create(
            idmantencion=self,
            accion=accion,
            detalle=detalle,
            usuario=usuario,
        )

    def actualizar_ticket_relacionado(self, usuario=None):
        if self.idticket_id is None:
            return self

        ticket_relacionado = self.idticket
        if ticket_relacionado.estado == 'Abierto':
            ticket_relacionado.estado = 'En proceso'
            ticket_relacionado.save(update_fields=['estado'])
            detalle = f'Ticket "{ticket_relacionado.titulo}" pasó a "En proceso" al crear la mantención "{self.titulo}".'
            if usuario:
                ticket_relacionado.registrar_historial('Estado actualizado', detalle, usuario)
        return self

    def desactivar(self, usuario=None):
        if self.estado != 'Cerrado':
            self.estado = 'Cerrado'
            self.fechatermino = timezone.now()
            self.save(update_fields=['estado', 'fechatermino'])
        detalle = f'Mantención "{self.titulo}" desactivada/cerrada.'
        if usuario:
            self.registrar_historial('Desactivado', detalle, usuario)
        return self

    def __str__(self):
        return self.titulo

class asignacion(models.Model):
    idasignacion = models.AutoField(primary_key=True)
    idmantencion = models.ForeignKey('mantenciones.mantencion', on_delete=models.RESTRICT, related_name='asignaciones', null=True, blank=True, db_column='idmantencion')
    usuario = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, related_name='asignaciones', null=True, blank=True)
    fechaasignacion = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'asignacion'
        managed = True

    def __str__(self):
        return f'{self.usuario} -> {self.idmantencion}'