from django.db import models
from django.conf import settings

# Create your models here.
class historial(models.Model):
    idhistorial = models.AutoField(primary_key=True)
    idticket = models.ForeignKey('tickets.ticket', on_delete=models.RESTRICT, null=True, blank=True, db_column='idticket')
    idmantencion = models.ForeignKey('mantenciones.mantencion', on_delete=models.RESTRICT, null=True, blank=True, db_column='idmantencion')
    accion = models.CharField(max_length=50)
    detalle = models.TextField(max_length=1000)
    fechacambio = models.DateTimeField(auto_now_add=True)
    usuario = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, related_name='historiales', null=True, blank=True)

    class Meta:
        db_table = 'historial'
        managed = True

    @property
    def objetivo(self):
        if self.idticket_id:
            return f'Ticket #{self.idticket_id}'
        if self.idmantencion_id:
            return f'Mantención #{self.idmantencion_id}'
        return 'Sistema'

    def __str__(self):
        return self.detalle