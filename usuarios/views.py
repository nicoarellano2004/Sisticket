from django.shortcuts import render, redirect, get_object_or_404
from django.core.exceptions import PermissionDenied
from django.contrib.auth.models import Group
from django.contrib.auth.decorators import permission_required, login_required
from django.db.models import Q

from usuarios.models import Usuario
from usuarios.forms import UsuarioForm, UsuarioEditForm

ROLES_PREDEFINIDOS = ('Jefe de mantencion', 'Funcionario', 'Trabajador')


def asegurar_roles_predeterminados():
    from usuarios.apps import configurar_permisos_predeterminados

    for nombre in ROLES_PREDEFINIDOS:
        Group.objects.get_or_create(name=nombre)

    configurar_permisos_predeterminados(sender=None)
    return Group.objects.filter(name__in=ROLES_PREDEFINIDOS).order_by('name')


def asignar_rol(usuario, rol):
    nombre_rol = rol

    # El modal de edición puede enviar el nombre o el ID del grupo.
    if str(rol).isdigit():
        grupo = Group.objects.filter(pk=int(rol)).first()
        if not grupo:
            return False
        nombre_rol = grupo.name

    if nombre_rol not in ROLES_PREDEFINIDOS:
        return False

    grupo, creado = Group.objects.get_or_create(name=nombre_rol)
    usuario.groups.clear()
    usuario.groups.add(grupo)
    return True


@login_required
@permission_required('usuarios.view_usuario', raise_exception=True)
def lista_usuarios(request):
    if request.method == 'POST' and 'usuario_id' not in request.POST:
        form = UsuarioForm(request.POST, request.FILES)
        if form.is_valid():
            usuario = form.save(commit=False)
            usuario.save()
            asignar_rol(usuario, form.cleaned_data.get('rol'))
            return redirect('listar_usuarios')

        usuarios = Usuario.objects.all()
        grupos = asegurar_roles_predeterminados()
        return render(request, 'lista_usuarios.html', {
            'usuarios': usuarios,
            'form': form,
            'grupos': grupos,
            'abrir_modal_crear': True,
        })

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
        asignar_rol(usuario, request.POST.get('rol', ''))
        return redirect('listar_usuarios')

    usuarios = Usuario.objects.all().prefetch_related('groups')

    nombre = request.GET.get('nombre', '').strip()
    estado = request.GET.get('estado', '')
    rol = request.GET.get('rol', '')

    if nombre:
        usuarios = usuarios.filter(
            Q(first_name__icontains=nombre) |
            Q(last_name__icontains=nombre) |
            Q(username__icontains=nombre)
        )

    if estado == 'activo':
        usuarios = usuarios.filter(is_active=True)
    elif estado == 'inactivo':
        usuarios = usuarios.filter(is_active=False)

    if rol:
        usuarios = usuarios.filter(groups__name=rol).distinct()

    form = UsuarioForm()
    grupos = asegurar_roles_predeterminados()
    return render(request, 'lista_usuarios.html', {
        'usuarios': usuarios,
        'form': form,
        'grupos': grupos,
        'filtros': {
            'nombre': nombre,
            'estado': estado,
            'rol': rol,
        },
    })


def crear_usuario(request):
    if request.method == 'POST':
        form = UsuarioForm(request.POST, request.FILES)
        if form.is_valid():
            usuario = form.save(commit=False)
            usuario.save()
            asignar_rol(usuario, form.cleaned_data.get('rol'))
            return redirect('listar_usuarios')

        usuarios = Usuario.objects.all()
        grupos = asegurar_roles_predeterminados()
        return render(request, 'lista_usuarios.html', {
            'usuarios': usuarios,
            'form': form,
            'grupos': grupos,
        })

    return redirect('listar_usuarios')


def editar_usuario(request, pk):
    usuario = get_object_or_404(Usuario, pk=pk)
    grupos = asegurar_roles_predeterminados()

    if request.method == 'POST':
        form = UsuarioEditForm(request.POST, request.FILES, instance=usuario)
        if form.is_valid():
            usuario = form.save(commit=False)
            usuario.save()
            asignar_rol(usuario, form.cleaned_data.get('rol'))
            return redirect('listar_usuarios')

        usuarios = Usuario.objects.all()
        return render(request, 'lista_usuarios.html', {
            'usuarios': usuarios,
            'form': form,
            'grupos': grupos,
        })

    form = UsuarioEditForm(instance=usuario)
    return render(request, 'lista_usuarios.html', {
        'usuarios': Usuario.objects.all(),
        'form': form,
        'grupos': grupos,
    })


@login_required
def perfil_usuario(request, pk):
    if request.user.pk != pk:
        raise PermissionDenied("No tienes permiso para ver este perfil.")
    usuario = get_object_or_404(Usuario, pk=pk)
    return render(request, 'perfil_usuario.html', {'usuario': usuario})


def cambiar_estado(request, pk):
    if request.method != 'POST':
        return redirect('listar_usuarios')

    usuario = get_object_or_404(Usuario, pk=pk)
    usuario.is_active = not usuario.is_active
    usuario.save()
    return redirect('listar_usuarios')