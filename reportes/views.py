from django.contrib.auth.decorators import login_required, permission_required
from django.shortcuts import render

from .services import construir_contexto_reporte


@login_required
@permission_required('reportes.ver_reporte_general', raise_exception=True)
def reporte_general(request):
    contexto = construir_contexto_reporte(request)
    return render(request, 'reporte.html', contexto)