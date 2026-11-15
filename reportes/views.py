from django.shortcuts import render
from django.db.models import Count, Q
from django.db.models.functions import TruncMonth
from django.http import HttpResponse
from datetime import datetime, timedelta
from collections import Counter
from django.utils import timezone

from evidencias.models import evidencia
from tickets.models import ticket
from mantenciones.models import mantencion

PRIORIDADES = ['baja', 'media', 'alta', 'urgente']
ESTADOS = ['abierto', 'en proceso', 'cerrado']

# Create your views here.

def fecha(valor):
    try:
        return datetime.strptime(valor, '%Y-%m-%d').date()
    except (TypeError, ValueError):
        return None

def _filtros(request):
    """Lee los filtros del formulario y devuelve (filtros, tickets, mantenciones)."""
    g = request.GET
    filtros = {
        'desde': fecha(g.get('desde')),
        'hasta': fecha(g.get('hasta')),
        'prioridad': g.get('prioridad', '').lower(),
        'estado': g.get('estado', '').lower(),
    }
    if filtros['prioridad'] not in PRIORIDADES:
        filtros['prioridad'] = ''
    if filtros['estado'] not in ESTADOS:
        filtros['estado'] = ''

    tickets = ticket.objects.all()
    mantenciones = mantencion.objects.select_related('idticket')

    if filtros['desde']:
        tickets = tickets.filter(fechacreacion__date__gte=filtros['desde'])
        mantenciones = mantenciones.filter(fechainicio__date__gte=filtros['desde'])
    if filtros['hasta']:
        tickets = tickets.filter(fechacreacion__date__lte=filtros['hasta'])
        mantenciones = mantenciones.filter(fechainicio__date__lte=filtros['hasta'])
    if filtros['prioridad']:
        tickets = tickets.filter(prioridad__iexact=filtros['prioridad'])
        mantenciones = mantenciones.filter(idticket__prioridad__iexact=filtros['prioridad'])
    if filtros['estado']:
        tickets = tickets.filter(estado__iexact=filtros['estado'])
        mantenciones = mantenciones.filter(estado__iexact=filtros['estado'])
    return filtros, tickets, mantenciones


def _contar(valores, orden):
    """Cuenta ignorando mayúsculas ('En proceso' y 'En Proceso' son lo mismo)."""
    conteo = Counter((v or '').strip().lower() for v in valores)
    filas = [(k.capitalize(), conteo.pop(k, 0)) for k in orden]
    filas += [(k.capitalize() or 'Sin dato', n) for k, n in conteo.items()]
    return filas


def _duracion_legible(delta):
    if delta is None:
        return 'Sin datos'
    horas = int(delta.total_seconds() // 3600)
    dias, horas = divmod(horas, 24)
    if dias:
        return f'{dias} d {horas} h'
    return f'{horas} h'

def reporte_general(request):
    filtros, tickets, mantenciones = _filtros(request)

    por_estado = _contar(tickets.values_list('estado', flat=True), ESTADOS)
    por_prioridad = _contar(tickets.values_list('prioridad', flat=True), PRIORIDADES)
    mant_por_estado = _contar(mantenciones.values_list('estado', flat=True), ESTADOS)

    abiertos = tickets.filter(Q(estado__iexact='Abierto') | Q(estado__iexact='En proceso'))
    cerrados = tickets.filter(Q(estado__iexact='Cerrado'))

    # Tiempo promedio de resolución (creación -> cierre) de los tickets ya terminados.
    duraciones = [
        t.fechacierre - t.fechacreacion
        for t in cerrados.filter(fechacierre__isnull=False)
        if t.fechacierre >= t.fechacreacion
    ]
    promedio = (sum(duraciones, timedelta()) / len(duraciones)) if duraciones else None

    por_mes = (
        tickets.annotate(mes=TruncMonth('fechacreacion'))
        .values('mes').annotate(n=Count('idticket')).order_by('mes')
    )
    por_mes = [(m['mes'].strftime('%m/%Y'), m['n']) for m in por_mes if m['mes']][-12:]

    ids_con_evidencia = set(
        evidencia.objects.filter(idmantencion__in=mantenciones.values_list('idmantencion', flat=True))
    )

    datos_graficos = {
        'estado': {'etiquetas': [e for e, _ in por_estado], 'valores': [n for _, n in por_estado]},
        'prioridad': {'etiquetas': [e for e, _ in por_prioridad], 'valores': [n for _, n in por_prioridad]},
        'mes': {'etiquetas': [e for e, _ in por_mes], 'valores': [n for _, n in por_mes]},
    }

    contexto = {
        'filtros': filtros,
        'estados': [e.capitalize() for e in ESTADOS],
        'prioridades': [p.capitalize() for p in PRIORIDADES],
        'total_tickets': tickets.count(),
        'total_abiertos': abiertos.count(),
        'total_cerrados': cerrados.count(),
        'urgentes_abiertos': abiertos.filter(prioridad__iexact='urgente').count(),
        'total_mantenciones': mantenciones.count(),
        'sin_ticket': mantenciones.filter(idticket__isnull=True).count(),
        'sin_evidencia': mantenciones.count() - len(ids_con_evidencia),
        'tickets_sin_mantencion': tickets.filter(mantencion__isnull=True).count(),
        'promedio_resolucion': _duracion_legible(promedio),
        'por_estado': por_estado,
        'por_prioridad': por_prioridad,
        'por_mes': por_mes,
        'mant_por_estado': mant_por_estado,
        'mas_antiguos': abiertos.order_by('fechacreacion')[:5],
        'datos_graficos': datos_graficos,
        'querystring': request.GET.urlencode(),
        'generado': timezone.now(),
    }
    return render(request, 'reporte.html', contexto)