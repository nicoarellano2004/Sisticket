from django import forms
from usuarios.models import Usuario
from django.core.exceptions import ValidationError


ROLES_PREDEFINIDOS = (
    ('Jefe de mantencion', 'Jefe de mantencion'),
    ('Funcionario', 'Funcionario'),
    ('Trabajador', 'Trabajador'),
)


def validar_rut(rut):
    rut = rut.strip().lower()

    if not rut or '-' not in rut:
        raise ValidationError('Ingrese el RUT con guion, por ejemplo: 11111111-1.')

    cuerpo, digito_verificador = rut.rsplit('-', 1)

    if not cuerpo.isdigit() or len(cuerpo) < 7 or len(cuerpo) > 8:
        raise ValidationError('El RUT debe contener 7 u 8 dígitos antes del guion.')

    if digito_verificador not in '0123456789k':
        raise ValidationError('El dígito verificador debe ser un número o la letra k.')

    suma = 0
    multiplicador = 2
    for numero in reversed(cuerpo):
        suma += int(numero) * multiplicador
        multiplicador = 2 if multiplicador == 7 else multiplicador + 1

    dv_calculado = 11 - (suma % 11)
    if dv_calculado == 11:
        dv_calculado = '0'
    elif dv_calculado == 10:
        dv_calculado = 'k'
    else:
        dv_calculado = str(dv_calculado)

    if digito_verificador != dv_calculado:
        raise ValidationError('El RUT ingresado no es válido. El dígito verificador no coincide.')

    return f'{cuerpo}-{digito_verificador}'


class UsuarioForm(forms.ModelForm):
    rol = forms.ChoiceField(
        choices=(('', 'Seleccione un rol'),) + ROLES_PREDEFINIDOS,
        required=True,
        label='Rol',
        widget=forms.Select(attrs={'class': 'form-select'}),
    )

    class Meta:
        model = Usuario
        fields = ['first_name', 'last_name', 'email', 'username', 'rut', 'password', 'rol', 'telefono', 'direccion', 'img']
        widgets = {
            'first_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Nombre', 'required': True}),
            'last_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Apellido', 'required': True}),
            'email': forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'Correo electrónico', 'required': True}),
            'username': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Nombre de usuario', 'required': True}),
            'rut': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'RUT (sin puntos ni guión)', 'required': True, 'pattern': r'^\d{7,8}-[0-9kK]$'}),
            'telefono': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Teléfono', 'required': True, 'pattern': r'^\+?\d{7,15}$'}),
            'direccion': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Dirección', 'required': True, 'minlength': 5}),
            'img': forms.FileInput(attrs={'class': 'form-control'}),
            'password': forms.PasswordInput(render_value=True, attrs={'class': 'form-control', 'placeholder': 'Contraseña', 'required': True}),
        }
        exclude = ['last_login', 'date_joined', 'groups', 'user_permissions', 'is_superuser', 'is_staff', 'is_active']

    def clean_rut(self):
        return validar_rut(self.cleaned_data['rut'])


class UsuarioEditForm(forms.ModelForm):
    rol = forms.ChoiceField(
        choices=ROLES_PREDEFINIDOS,
        required=True,
        label='Rol',
        widget=forms.Select(attrs={'class': 'form-select'}),
    )

    class Meta:
        model = Usuario
        fields = ['first_name', 'last_name', 'email', 'username', 'rut', 'telefono', 'direccion', 'img', 'rol']
        widgets = {
            'first_name': forms.TextInput(attrs={'class': 'form-control', 'required': True}),
            'last_name': forms.TextInput(attrs={'class': 'form-control', 'required': True}),
            'email': forms.EmailInput(attrs={'class': 'form-control', 'required': True}),
            'username': forms.TextInput(attrs={'class': 'form-control', 'required': True}),
            'rut': forms.TextInput(attrs={'class': 'form-control', 'required': True}),
            'telefono': forms.TextInput(attrs={'class': 'form-control', 'required': True}),
            'direccion': forms.TextInput(attrs={'class': 'form-control', 'required': True}),
            'img': forms.FileInput(attrs={'class': 'form-control'}),
        }
        exclude = ['last_login', 'date_joined', 'groups', 'user_permissions', 'is_superuser', 'is_staff', 'is_active', 'password']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance and self.instance.pk:
            grupo = self.instance.groups.filter(
                name__in=[nombre for nombre, etiqueta in ROLES_PREDEFINIDOS]
            ).first()
            if grupo:
                self.initial['rol'] = grupo.name