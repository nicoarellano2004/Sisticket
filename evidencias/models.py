from django.db import models

# Create your models here.
class evidencia(models.Model):
    idevidencia = models.AutoField(primary_key=True)
    idmantencion = models.ForeignKey('mantenciones.mantencion', on_delete=models.RESTRICT, null=True, blank=True, db_column='idmantencion')
    tipo = models.CharField(max_length=50)
    descripcion = models.TextField(max_length=1000)
    rutaarchivo = models.CharField(max_length=200, null=True, blank=True)
    fecharegistro = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'evidencia'
        managed = True

    def __str__(self):
        return self.descripcion