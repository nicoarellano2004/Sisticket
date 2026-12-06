from collections import Counter
from datetime import datetime, timedelta

from django.db.models import Count, Q
from django.db.models.functions import TruncMonth
from django.utils import timezone

from evidencias.models import evidencia
from mantenciones.models import mantencion
from tickets.models import ticket

PRIORIDADES = ['baja', 'media', 'alta', 'urgente']
ESTADOS = ['abierto', 'en proceso', 'cerrado']
ESTADOS_ABIERTOS = ['abierto', 'en proceso']


def parsear_fecha(valor):
    if not valor:
        return None
    try:
        return datetime.strptime(valor, '%Y-%m-%d').date()
    except (TypeError, ValueError):
        return None


def obtener_filtros(params):
    """Normaliza parámetros GET y devuelve (filtros, queryset_tickets, queryset_mantenciones)."""
    prioridad = (params.get('prioridad') or '').strip().lower()
    estado = (params.get('estado') or '').strip().lower()

    filtros = {
        'desde': parsear_fecha(params.get('desde')),
        'hasta': parsear_fecha(params.get('hasta')),
        'prioridad': prioridad if prioridad in PRIORIDADES else '',
        'estado': estado if estado in ESTADOS else '',
    }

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


def contar_por_orden(valores, orden):
    """Cuenta valores ignorando mayúsculas/espacios y respeta el orden indicado."""
    conteo = Counter((v or '').strip().lower() for v in valores)
    filas = [(clave.capitalize(), conteo.pop(clave, 0)) for clave in orden]
    filas.extend((clave.capitalize() or 'Sin dato', cantidad) for clave, cantidad in conteo.items())
    return filas


def formatear_duracion(delta):
    if delta is None:
        return 'Sin datos'
    horas_totales = int(delta.total_seconds() // 3600)
    dias, horas = divmod(horas_totales, 24)
    return f'{dias} d {horas} h' if dias else f'{horas} h'


def calcular_promedio_resolucion(tickets_cerrados):
    duraciones = [
        t.fechacierre - t.fechacreacion
        for t in tickets_cerrados.filter(fechacierre__isnull=False)
        if t.fechacierre >= t.fechacreacion
    ]
    if not duraciones:
        return None
    return sum(duraciones, timedelta()) / len(duraciones)


def construir_contexto_reporte(request):
    filtros, tickets, mantenciones = obtener_filtros(request.GET)

    por_estado = contar_por_orden(tickets.values_list('estado', flat=True), ESTADOS)
    por_prioridad = contar_por_orden(tickets.values_list('prioridad', flat=True), PRIORIDADES)
    mant_por_estado = contar_por_orden(mantenciones.values_list('estado', flat=True), ESTADOS)

    abiertos = tickets.filter(estado__iregex=r'^(abierto|en proceso)$')
    cerrados = tickets.filter(estado__iexact='cerrado')
    promedio = calcular_promedio_resolucion(cerrados)

    por_mes_qs = (
        tickets.annotate(mes=TruncMonth('fechacreacion'))
        .values('mes')
        .annotate(n=Count('idticket'))
        .order_by('mes')
    )
    por_mes = [
        (item['mes'].strftime('%m/%Y'), item['n'])
        for item in por_mes_qs
        if item['mes']
    ][-12:]

    ids_mantenciones = mantenciones.values_list('idmantencion', flat=True)
    # Nota: verifica si el campo FK en `evidencia` guarda el ID o el objeto; si es ID, values_list(..., flat=True) es más seguro.
    ids_con_evidencia = set(
        evidencia.objects.filter(idmantencion__in=ids_mantenciones).values_list('idmantencion', flat=True)
    )

    total_mantenciones = mantenciones.count()

    datos_graficos = {
        'estado': {
            'etiquetas': [etiqueta for etiqueta, _ in por_estado],
            'valores': [valor for _, valor in por_estado],
        },
        'prioridad': {
            'etiquetas': [etiqueta for etiqueta, _ in por_prioridad],
            'valores': [valor for _, valor in por_prioridad],
        },
        'mes': {
            'etiquetas': [etiqueta for etiqueta, _ in por_mes],
            'valores': [valor for _, valor in por_mes],
        },
    }

    return {
        'filtros': filtros,
        'estados': [e.capitalize() for e in ESTADOS],
        'prioridades': [p.capitalize() for p in PRIORIDADES],
        'total_tickets': tickets.count(),
        'total_abiertos': abiertos.count(),
        'total_cerrados': cerrados.count(),
        'urgentes_abiertos': abiertos.filter(prioridad__iexact='urgente').count(),
        'total_mantenciones': total_mantenciones,
        'sin_ticket': mantenciones.filter(idticket__isnull=True).count(),
        'sin_evidencia': total_mantenciones - len(ids_con_evidencia),
        'tickets_sin_mantencion': tickets.filter(mantencion__isnull=True).count(),
        'promedio_resolucion': formatear_duracion(promedio),
        'por_estado': por_estado,
        'por_prioridad': por_prioridad,
        'por_mes': por_mes,
        'mant_por_estado': mant_por_estado,
        'mas_antiguos': abiertos.order_by('fechacreacion')[:5],
        'datos_graficos': datos_graficos,
        'querystring': request.GET.urlencode(),
        'generado': timezone.now(),
    }