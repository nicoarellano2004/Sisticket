from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required, permission_required
from .models import mantencion, asignacion
from .forms import MantencionForm, MantencionEditForm

# Create your views here.

@permission_required('mantenciones.view_mantencion', raise_exception=True)
@login_required
def lista_mantenciones(request):
    mantenciones = mantencion.objects.order_by('-fechainicio')
    form = MantencionForm()
    return render(request, 'lista_mantenciones.html', {'mantenciones': mantenciones, 'form': form})

def crear_mantencion(request):
    if request.method == 'POST':
        form = MantencionForm(request.POST)
        if form.is_valid():
            mantencion_obj = form.save(commit=False)
            mantencion_obj.usuario = request.user
            mantencion_obj.save()

            usuarios_asignados = form.cleaned_data.get('usuarios_asignados') or []
            for usuario_asignado in usuarios_asignados:
                asignacion.objects.create(
                    idmantencion=mantencion_obj,
                    usuario=usuario_asignado,
                )

            mantencion_obj.actualizar_ticket_relacionado(request.user)
            mantencion_obj.registrar_historial(
                'Creado',
                f'Mantención "{mantencion_obj.titulo}" creada.',
                request.user,
            )
            if usuarios_asignados:
                nombres = ', '.join(
                    u.get_full_name() or u.username for u in usuarios_asignados
                )
                mantencion_obj.registrar_historial(
                    'Asignación',
                    f'Mantención asignada a: {nombres}.',
                    request.user,
                )
            return redirect('listar_mantenciones')
        else:
            mantenciones = mantencion.objects.order_by('-fechainicio')
            return render(request, 'lista_mantenciones.html', {'mantenciones': mantenciones, 'form': form})
    return redirect('listar_mantenciones')

def editar_mantencion(request, pk):
    mantencion_obj = mantencion.objects.get(idmantencion=pk)

    if request.method == 'POST':
        form = MantencionEditForm(request.POST, instance=mantencion_obj)
        if form.is_valid():
            antes = mantencion.objects.get(idmantencion=pk)
            actualizado = form.save()

            usuarios_nuevos = form.cleaned_data.get('usuarios_asignados') or []
            asignaciones_actuales = list(asignacion.objects.filter(idmantencion=actualizado))
            usuarios_actuales = {a.usuario_id for a in asignaciones_actuales if a.usuario_id}
            nuevos_ids = {u.pk for u in usuarios_nuevos}

            for asigna in asignaciones_actuales:
                if asigna.usuario_id not in nuevos_ids:
                    asigna.delete()

            for usuario_id in nuevos_ids - usuarios_actuales:
                asignacion.objects.create(idmantencion=actualizado, usuario_id=usuario_id)

            cambios = []
            for campo in ['titulo', 'descripcion', 'prioridad', 'estado', 'observaciones']:
                if getattr(antes, campo) != getattr(actualizado, campo):
                    cambios.append(f'{campo}: {getattr(antes, campo)} → {getattr(actualizado, campo)}')
            if cambios:
                actualizado.registrar_historial(
                    'Modificado',
                    'Se actualizaron los campos: ' + '; '.join(cambios) + '.',
                    request.user,
                )
            return redirect('listar_mantenciones')
        mantenciones = mantencion.objects.order_by('-fechainicio')
        return render(request, 'lista_mantenciones.html', {'mantenciones': mantenciones, 'form': form})
            
    form = MantencionEditForm(instance=mantencion_obj)
    return render(request, 'lista_mantenciones.html', {'mantenciones': mantencion.objects.order_by('-fechainicio'), 'form': form})


def desactivar_mantencion(request, pk):
    if request.method != 'POST':
        return redirect('listar_mantenciones')

    mantencion_obj = mantencion.objects.get(idmantencion=pk)
    mantencion_obj.desactivar(request.user)
    return redirect('listar_mantenciones')