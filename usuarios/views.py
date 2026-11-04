from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.models import Group, Permission
from django.contrib.auth.decorators import permission_required, login_required
from usuarios.models import Usuario
from usuarios.forms import UsuarioForm, UsuarioEditForm

# Create your views here.

@permission_required('usuarios.view_usuario', raise_exception=True)
@login_required
def lista_usuarios(request):
    if request.method == 'POST' and 'usuario_id' in request.POST:
        usuario = get_object_or_404(Usuario, pk=request.POST.get('usuario_id'))
        usuario.first_name = request.POST.get('first_name', usuario.first_name)
        usuario.last_name = request.POST.get('last_name', usuario.last_name)
        usuario.email = request.POST.get('email', usuario.email)
        usuario.username = request.POST.get('username', usuario.username)
        usuario.rut = request.POST.get('rut', usuario.rut)
        usuario.telefono = request.POST.get('telefono', usuario.telefono)
        usuario.direccion = request.POST.get('direccion', usuario.direccion)

        if 'img' in request.FILES and request.FILES['img']:
            usuario.img = request.FILES['img']

        usuario.save()

        rol_id = request.POST.get('rol')
        if rol_id:
            grupo = get_object_or_404(Group, pk=rol_id)
            usuario.groups.clear()
            usuario.groups.add(grupo)

        return redirect('listar_usuarios')

    usuarios = Usuario.objects.all()
    form = UsuarioForm()
    grupos = Group.objects.order_by('name')
    permisos_disponibles = Permission.objects.select_related('content_type').order_by('content_type__app_label', 'content_type__model', 'name')
    return render(request, 'lista_usuarios.html', {'usuarios': usuarios, 'form': form, 'grupos': grupos, 'permisos_disponibles': permisos_disponibles})

def crear_usuario(request):
    if request.method == 'POST':
        form = UsuarioForm(request.POST, request.FILES)
        if form.is_valid():
            usuario = form.save(commit=False)
            usuario.save()
            rol = form.cleaned_data.get('rol')
            if rol:
                usuario.groups.add(rol)
            return redirect('listar_usuarios')
        usuarios = Usuario.objects.all()
        grupos = Group.objects.order_by('name')
        permisos_disponibles = Permission.objects.select_related('content_type').order_by('content_type__app_label', 'content_type__model', 'name')
        return render(request, 'lista_usuarios.html', {'usuarios': usuarios, 'form': form, 'grupos': grupos, 'permisos_disponibles': permisos_disponibles})

    return redirect('listar_usuarios')

def editar_usuario(request, pk):
    usuario = get_object_or_404(Usuario, pk=pk)
    grupos = Group.objects.order_by('name')

    if request.method == 'POST':
        form = UsuarioEditForm(request.POST, request.FILES, instance=usuario)
        if form.is_valid():
            usuario = form.save(commit=False)
            usuario.save()
            rol = form.cleaned_data.get('rol')
            if rol:
                usuario.groups.clear()
                usuario.groups.add(rol)
            return redirect('listar_usuarios')
        usuarios = Usuario.objects.all()
        permisos_disponibles = Permission.objects.select_related('content_type').order_by('content_type__app_label', 'content_type__model', 'name')
        return render(request, 'lista_usuarios.html', {'usuarios': usuarios, 'form': form, 'grupos': grupos, 'permisos_disponibles': permisos_disponibles})

    form = UsuarioEditForm(instance=usuario)
    return render(request, 'lista_usuarios.html', {'usuarios': Usuario.objects.all(), 'form': form, 'grupos': grupos, 'permisos_disponibles': Permission.objects.select_related('content_type').order_by('content_type__app_label', 'content_type__model', 'name')})

@login_required
def perfil_usuario(request, pk):
    usuario = get_object_or_404(Usuario, pk=pk)
    return render(request, 'perfil_usuario.html', {'usuario': usuario})

def crear_rol(request):
    if request.method == 'POST':
        nombre_rol = request.POST.get('nombre_rol', '').strip()
        permisos_seleccionados = request.POST.getlist('permisos')
        if nombre_rol:
            grupo, creado = Group.objects.get_or_create(name=nombre_rol)
            permisos = Permission.objects.filter(id__in=permisos_seleccionados)
            grupo.permissions.set(permisos)
    return redirect('listar_usuarios')

def cambiar_estado(request, pk):
    if request.method != 'POST':
        return redirect('listar_usuarios')
    
    usuario = get_object_or_404(Usuario, pk=pk)
    usuario.is_active = not usuario.is_active
    usuario.save()
    return redirect('listar_usuarios')