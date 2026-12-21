from django.contrib.auth.forms import UserCreationForm
from django import forms
from .models import Usuario

class RegistroForm(UserCreationForm):
    email = forms.EmailField(required=True)
    telefono = forms.CharField(max_length=20, required=False)
    localidad = forms.CharField(max_length=100, required=False)
    grupo_sanguineo = forms.ChoiceField(choices=[
        ('', 'No sé / Prefiero no indicar'),
        ('A+', 'A+'),
        ('A-', 'A-'),
        ('B+', 'B+'),
        ('B-', 'B-'),
        ('AB+', 'AB+'),
        ('AB-', 'AB-'),
        ('O+', 'O+'),
        ('O-', 'O-'),
    ], required=False)
    es_donante = forms.BooleanField(required=False, label='Quiero registrarme como donante')

    class Meta:
        model = Usuario
        fields = ['username', 'email', 'telefono', 'localidad', 'grupo_sanguineo', 'es_donante', 'password1', 'password2']

    def clean_email(self):
        email = self.cleaned_data.get('email')
        if Usuario.objects.filter(email=email).exists():
            raise forms.ValidationError('Ya existe una cuenta con este correo electrónico.')
        return email


class EditarPerfilForm(forms.ModelForm):
    class Meta:
        model = Usuario
        fields = ['first_name', 'last_name', 'email', 'telefono', 'localidad', 'grupo_sanguineo', 'es_donante']
        labels = {
            'first_name': 'Nombre',
            'last_name': 'Apellido',
            'email': 'Email',
            'telefono': 'Teléfono',
            'localidad': 'Localidad',
            'grupo_sanguineo': 'Grupo sanguíneo',
            'es_donante': 'Quiero registrarme como donante',
        }

    def clean_email(self):
        email = self.cleaned_data.get('email')
        if Usuario.objects.filter(email=email).exclude(id=self.instance.id).exists():
            raise forms.ValidationError('Ya existe una cuenta con este correo electrónico.')
        return email