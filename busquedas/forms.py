from django import forms
from .models import Busqueda, ContenidoInicio, ImagenCarrusel, ContenidoInformacion, PuntoDonacion

class BusquedaForm(forms.ModelForm):
    class Meta:
        model = Busqueda
        fields = ['titulo', 'grupo_sanguineo', 'hospital', 'localidad', 'fecha_limite', 'mensaje']
        labels = {
            'titulo': 'Título',
            'grupo_sanguineo': 'Grupo sanguíneo requerido',
            'hospital': 'Hospital o lugar',
            'localidad': 'Localidad',
            'fecha_limite': 'Fecha límite (opcional)',
            'mensaje': 'Mensaje adicional (opcional)',
        }
        widgets = {
            'fecha_limite': forms.DateInput(attrs={'type': 'date'}),
        }

class ContenidoInicioForm(forms.ModelForm):
    class Meta:
        model = ContenidoInicio
        fields = '__all__'

class ContenidoInformacionForm(forms.ModelForm):
    class Meta:
        model = ContenidoInformacion
        fields = '__all__'        

class ImagenCarruselForm(forms.ModelForm):
    class Meta:
        model = ImagenCarrusel
        fields = ['imagen', 'url_youtube', 'titulo', 'subtitulo', 'orden', 'activa']
        
class PuntoDonacionForm(forms.ModelForm):
    class Meta:
        model = PuntoDonacion
        fields = ['nombre', 'direccion', 'orden', 'activo']