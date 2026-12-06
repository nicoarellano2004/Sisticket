from django.db import models


class ReporteGeneral(models.Model):

    class Meta:
        managed = False
        default_permissions = ()
        permissions = [
            ('ver_reporte_general', 'Puede ver el reporte general'),
        ]
        verbose_name = 'Reporte general'
        verbose_name_plural = 'Reportes generales'