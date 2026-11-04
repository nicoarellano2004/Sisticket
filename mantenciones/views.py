from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required, permission_required
from .models import mantencion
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
            form.save()
            return redirect('listar_mantenciones')
        mantenciones = mantencion.objects.order_by('-fechainicio')
        return render(request, 'lista_mantenciones.html', {'mantenciones': mantenciones, 'form': form})
            
    form = MantencionEditForm(instance=mantencion_obj)
    return render(request, 'lista_mantenciones.html', {'mantenciones': mantencion.objects.order_by('-fechainicio'), 'form': form})