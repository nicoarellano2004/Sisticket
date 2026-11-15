from django import forms
from .models import mantencion
from tickets.models import ticket
from usuarios.models import Usuario

class MantencionForm(forms.ModelForm):
    idticket = forms.ChoiceField(
        widget=forms.Select(attrs={'class': 'form-select'}),
        required=True
    )

    usuarios_asignados = forms.ModelMultipleChoiceField(
        queryset=Usuario.objects.all(),
        required=False,
        widget=forms.SelectMultiple(attrs={'class': 'form-select', 'size': '6'}),
        label='Asignar usuarios'
    )

    prioridad = forms.ChoiceField(
        choices=[
            ('', 'Seleccione prioridad'),
            ('Baja', 'Baja'),
            ('Media', 'Media'),
            ('Alta', 'Alta'),
            ('Urgente', 'Urgente'),
        ],
        widget=forms.Select(attrs={'class': 'form-select', 'required': True}),
    )

    fechainicio = forms.DateTimeField(
        required=True,
        widget=forms.DateTimeInput(attrs={'class': 'form-control', 'type': 'datetime-local', 'required': True}),
    )

    fechatermino = forms.DateTimeField(
        required=True,
        widget=forms.DateTimeInput(attrs={'class': 'form-control', 'type': 'datetime-local', 'required': True}),
    )

    class Meta:
        model = mantencion
        fields = ['idticket', 'titulo', 'descripcion', 'prioridad', 'observaciones', 'fechainicio', 'fechatermino', 'usuarios_asignados']
        widgets = {
            'titulo': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ej. Falla en servidor', 'required': True, 'minlength': 3}),
            'descripcion': forms.Textarea(attrs={'class': 'form-control', 'rows': 4, 'placeholder': 'Describe la mantención a realizar', 'required': True, 'minlength': 10}),
            'observaciones': forms.Textarea(attrs={'class': 'form-control', 'rows': 4, 'placeholder': 'Observaciones adicionales (opcional)'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        opciones_personalizadas = [
            ('', 'Seleccione un ticket...'),
            ('none', 'Ninguno'),
        ]

        tickets = [(str(t.pk), str(t)) for t in ticket.objects.all()]
        self.fields['idticket'].choices = opciones_personalizadas + tickets

    def clean_idticket(self):
        id_seleccionado = self.cleaned_data.get('idticket')

        if id_seleccionado == 'none':
            return None
        
        try:
            return ticket.objects.get(pk=id_seleccionado)
        except ticket.DoesNotExist:
            raise forms.ValidationError("El ticket seleccionado no es válido.")

class MantencionEditForm(forms.ModelForm):
    usuarios_asignados = forms.ModelMultipleChoiceField(
        queryset=Usuario.objects.all(),
        required=False,
        widget=forms.SelectMultiple(attrs={'class': 'form-select', 'size': '6'}),
        label='Asignar usuarios'
    )

    prioridad = forms.ChoiceField(
        choices=[
            ('', 'Seleccione prioridad'),
            ('Baja', 'Baja'),
            ('Media', 'Media'),
            ('Alta', 'Alta'),
            ('Urgente', 'Urgente'),
        ],
        widget=forms.Select(attrs={'class': 'form-select', 'required': True}),
    )

    fechainicio = forms.DateTimeField(
        required=True,
        widget=forms.DateTimeInput(attrs={'class': 'form-control', 'type': 'datetime-local', 'required': True}),
    )

    fechatermino = forms.DateTimeField(
        required=True,
        widget=forms.DateTimeInput(attrs={'class': 'form-control', 'type': 'datetime-local', 'required': True}),
    )

    class Meta:
        model = mantencion
        fields = ['titulo', 'descripcion', 'prioridad', 'observaciones', 'fechainicio', 'fechatermino', 'usuarios_asignados']
        widgets = {
            'titulo': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ej. Falla en servidor', 'required': True, 'minlength': 3}),
            'descripcion': forms.Textarea(attrs={'class': 'form-control', 'rows': 4, 'placeholder': 'Describe la mantención a realizar', 'required': True, 'minlength': 10}),
            'observaciones': forms.Textarea(attrs={'class': 'form-control', 'rows': 4, 'placeholder': 'Observaciones adicionales (opcional)'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance and self.instance.pk:
            self.fields['usuarios_asignados'].initial = [a.usuario for a in self.instance.asignaciones.all() if a.usuario]

    