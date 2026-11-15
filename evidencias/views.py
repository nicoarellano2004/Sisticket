from django.shortcuts import render, redirect
from django.core.files.storage import FileSystemStorage
from mantenciones.models import mantencion
from evidencias.models import evidencia

# Create your views here.

def adjuntar_evidencia(request):
    if request.method == 'POST':
        id_mantencion = request.POST.get('idmantencion')
        tipos = request.POST.getlist('tipo')
        descripciones = request.POST.getlist('descripcion')
        archivos = request.FILES.getlist('rutaarchivo')

        try:
            mantencion_obj = mantencion.objects.get(pk=id_mantencion)
        except mantencion.DoesNotExist:
            return redirect('listar_mantenciones')

        total = max(len(tipos), len(descripciones), len(archivos))

        for index in range(total):
            tipo = tipos[index] if index < len(tipos) else ''
            descripcion = descripciones[index] if index < len(descripciones) else ''
            archivo = archivos[index] if index < len(archivos) else None

            if not archivo or not tipo or not descripcion:
                continue

            fs = FileSystemStorage()
            filename = fs.save(archivo.name, archivo)
            uploaded_file_url = fs.url(filename)

            evidencia.objects.create(
                idmantencion=mantencion_obj,
                tipo=tipo,
                descripcion=descripcion,
                rutaarchivo=uploaded_file_url
            )

        return redirect('listar_mantenciones')