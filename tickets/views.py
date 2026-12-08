from django.db.models import Q
from django.shortcuts import render, redirect
from django.core.files.storage import FileSystemStorage
from django.shortcuts import get_object_or_404
from django.contrib.auth.decorators import login_required, permission_required

from .forms import TicketForm
from .models import ticket, ticketimagenes


@login_required
@permission_required('tickets.view_ticket', raise_exception=True)
def lista_tickets(request):
    tickets = ticket.objects.select_related('usuario').prefetch_related('ticketimagenes_set')

    es_jefe = request.user.groups.filter(name='Jefe de mantencion').exists()
    es_funcionario_o_trabajador = request.user.groups.filter(
        name__in=['Funcionario', 'Trabajador']
    ).exists()

    if es_funcionario_o_trabajador and not es_jefe:
        tickets = tickets.filter(usuario=request.user)

    tickets = tickets.order_by('fechacreacion', 'idticket')

    numero = request.GET.get('numero', '').strip()
    estado = request.GET.get('estado', '').strip()
    desde = request.GET.get('desde', '').strip()
    hasta = request.GET.get('hasta', '').strip()
    responsable = request.GET.get('responsable', '').strip()

    if numero:
        tickets = tickets.filter(idticket__icontains=numero)
    if estado:
        tickets = tickets.filter(estado__iexact=estado)
    if desde:
        tickets = tickets.filter(fechacreacion__date__gte=desde)
    if hasta:
        tickets = tickets.filter(fechacreacion__date__lte=hasta)
    if responsable:
        tickets = tickets.filter(
            Q(usuario__username__icontains=responsable)
            | Q(usuario__first_name__icontains=responsable)
            | Q(usuario__last_name__icontains=responsable)
        )

    form = TicketForm()
    return render(request, 'lista_tickets.html', {
        'tickets': tickets,
        'form': form,
        'filtros': {
            'numero': numero,
            'estado': estado,
            'desde': desde,
            'hasta': hasta,
            'responsable': responsable,
        }
    })

@permission_required('tickets.add_ticket', raise_exception=True)
def crear_ticket(request):
    if request.method == 'POST':
        form = TicketForm(request.POST, request.FILES)
        if form.is_valid():
            ticket_obj = form.save(commit=False)
            ticket_obj.usuario = request.user
            ticket_obj.save()
            archivos = request.FILES.getlist('imagenes')
            
            for archivo in archivos:
                ticketimagenes.objects.create(
                    idticket=ticket_obj,
                    rutaarchivo=archivo,
                )

            ticket_obj.registrar_historial(
                'Creado',
                f'Ticket "{ticket_obj.titulo}" creado.',
                request.user,
            )
            return redirect('listar_tickets')
        tickets = ticket.objects.order_by('-fechacreacion')
        return render(request, 'lista_tickets.html', {'tickets': tickets, 'form': form})

    return redirect('listar_tickets')

def editar_ticket(request, pk):
    ticket_obj = ticket.objects.get(idticket=pk)

    if request.method == 'POST':
        form = TicketForm(request.POST, request.FILES, instance=ticket_obj)
        if form.is_valid():
            antes = ticket.objects.get(idticket=pk)
            actualizado = form.save()

            archivos = request.FILES.getlist('imagenes')
            if archivos:
                ticketimagenes.objects.filter(idticket=actualizado).delete()
                for archivo in archivos:
                    ticketimagenes.objects.create(
                        idticket=actualizado,
                        rutaarchivo=archivo,
                    )

            cambios = []
            for campo in ['titulo', 'descripcion', 'prioridad', 'estado']:
                if getattr(antes, campo) != getattr(actualizado, campo):
                    cambios.append(f'{campo}: {getattr(antes, campo)} → {getattr(actualizado, campo)}')
            if cambios:
                actualizado.registrar_historial(
                    'Modificado',
                    'Se actualizaron los campos: ' + '; '.join(cambios) + '.',
                    request.user,
                )
            return redirect('listar_tickets')
        tickets = ticket.objects.order_by('-fechacreacion')
        return render(request, 'lista_tickets.html', {'tickets': tickets, 'form': form})

    form = TicketForm(instance=ticket_obj)
    return render(request, 'lista_tickets.html', {'tickets': ticket.objects.order_by('-fechacreacion'), 'form': form})

def eliminar_ticket(request, pk):
    if request.method != 'POST':
        return redirect('listar_tickets')

    ticket_obj = get_object_or_404(ticket, idticket=pk)
    ticket_obj.eliminar_logico(request.user)
    return redirect('listar_tickets')