from django.db import models
from django.shortcuts import render

from .models import historial


def lista_historiales(request):
    historiales = historial.objects.select_related('idticket', 'idmantencion', 'usuario').order_by('-fechacambio')

    numero = request.GET.get('numero', '').strip()
    accion = request.GET.get('accion', '').strip()
    tipo_objetivo = request.GET.get('tipo_objetivo', '').strip()

    if numero:
        numero = numero.replace('TK-', '').replace('MT-', '').strip()
        historiales = historiales.filter(
            models.Q(idticket__idticket__icontains=numero) |
            models.Q(idmantencion__idmantencion__icontains=numero)
        )

    if accion:
        historiales = historiales.filter(accion__icontains=accion)

    if tipo_objetivo:
        if tipo_objetivo == 'ticket':
            historiales = historiales.filter(idticket__isnull=False)
        elif tipo_objetivo == 'mantencion':
            historiales = historiales.filter(idmantencion__isnull=False)

    return render(request, 'lista_historiales.html', {
        'historiales': historiales,
        'filtros': {
            'numero': numero,
            'accion': accion,
            'tipo_objetivo': tipo_objetivo,
        }
    })
