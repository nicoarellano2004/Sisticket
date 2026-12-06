from django.apps import AppConfig


ROLES_Y_PERMISOS = {
    'Jefe de mantencion': {
        'tickets': ('ticket', ('view',)),
        'mantenciones': ('mantencion', ('add', 'change', 'view',)),
        'historiales': ('historial', ('view',)),
        'usuarios': ('usuario', ('add', 'change', 'delete', 'view')),
    },
    'Funcionario': {
        'tickets': ('ticket', ('add', 'change', 'view')),
    },
    'Trabajador': {
        'tickets': ('ticket', ('view',)),
        'mantenciones': ('mantencion', ('view',)),
        'evidencias': ('evidencia', ('add', 'view')),
    },
}


class UsuariosConfig(AppConfig):
    name = 'usuarios'

    def ready(self):
        from django.db.models.signals import post_migrate

        post_migrate.connect(configurar_permisos_predeterminados, sender=self)


def configurar_permisos_predeterminados(sender, **kwargs):
    from django.contrib.auth.models import Group, Permission

    for nombre_rol, aplicaciones in ROLES_Y_PERMISOS.items():
        grupo, creado = Group.objects.get_or_create(name=nombre_rol)
        codename_ids = set()

        for nombre_app, (nombre_modelo, acciones) in aplicaciones.items():
            if isinstance(acciones, str):
                acciones = (acciones,)

            codenames = [f'{accion}_{nombre_modelo}' for accion in acciones]
            codename_ids.update(
                Permission.objects.filter(
                    content_type__app_label=nombre_app,
                    codename__in=codenames,
                ).values_list('id', flat=True)
            )

        grupo.permissions.set(Permission.objects.filter(id__in=codename_ids))
