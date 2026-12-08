from django import forms
from .models import ticket

class MultipleFileInput(forms.ClearableFileInput):
    allow_multiple_selected = True

class MultipleFileField(forms.FileField):
    def __init__(self, *args, **kwargs):
        kwargs.setdefault("widget", MultipleFileInput(attrs={
            'class': 'form-control',
            'accept': 'image/*'
        }))
        super().__init__(*args, **kwargs)

    def clean(self, data, initial=None):
        single_file_clean = super().clean
        if isinstance(data, (list, tuple)):
            return [single_file_clean(d, initial) for d in data]
        return [single_file_clean(data, initial)] if data else []

class TicketForm(forms.ModelForm):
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

    imagenes = MultipleFileField(required=False, label='Adjuntar imágenes')

    class Meta:
        model = ticket
        fields = ['titulo', 'descripcion', 'prioridad']
        widgets = {
            'titulo': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ej. Falla en servidor', 'required': True, 'minlength': 3}),
            'descripcion': forms.Textarea(attrs={'class': 'form-control', 'rows': 4, 'placeholder': 'Describe el problema o solicitud de mantenimiento', 'required': True, 'minlength': 10}),
        }