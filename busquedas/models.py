from django.db import models
from django.conf import settings
import re

GRUPOS_SANGUINEOS = [
    ('A+', 'A+'),
    ('A-', 'A-'),
    ('B+', 'B+'),
    ('B-', 'B-'),
    ('AB+', 'AB+'),
    ('AB-', 'AB-'),
    ('O+', 'O+'),
    ('O-', 'O-'),
]

LOCALIDADES = [
    ('Rafaela', 'Rafaela'),
    ('Sunchales', 'Sunchales'),
    ('Susana', 'Susana'),
    ('Lehmann', 'Lehmann'),
    ('San Cristóbal', 'San Cristóbal'),
    ('Frontera', 'Frontera'),
    ('Coronel Fraga', 'Coronel Fraga'),
    ('Bella Italia', 'Bella Italia'),
    ('Otra', 'Otra'),
]

class Busqueda(models.Model):
    usuario = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE) #se vincula cada una al usuario, si se borra el user, también la busqueda    
    titulo = models.CharField(max_length=200, default='Sin título')
    grupo_sanguineo = models.CharField(max_length=3, choices=GRUPOS_SANGUINEOS)
    hospital = models.CharField(max_length=200)
    fecha_limite = models.DateTimeField(blank=True, null=True)
    mensaje = models.TextField(blank=True)
    activa = models.BooleanField(default=True)
    localidad = models.CharField(max_length=100, choices=LOCALIDADES, blank=True)
    fecha_publicacion = models.DateTimeField(auto_now_add=True)

#al inicio lo modifica el admin
class ContenidoInicio(models.Model):
    titulo_principal = models.CharField(max_length=200)
    descripcion_principal = models.TextField()
    titulo_seccion1 = models.CharField(max_length=200)
    texto_seccion1 = models.TextField()
    titulo_seccion2 = models.CharField(max_length=200)
    texto_seccion2 = models.TextField()

    class Meta:
        verbose_name = "Contenido de Inicio"
        
        def __str__(self):
            return 'Contenido de la página de inicio'
        

class ImagenCarrusel(models.Model):
    imagen = models.ImageField(upload_to='carrusel/', blank=True, null=True)
    url_youtube = models.URLField(blank=True, help_text='Si cargás un video, se muestra en vez de la imagen en este slide.')
    titulo = models.CharField(max_length=200, blank=True)
    subtitulo = models.CharField(max_length=300, blank=True)
    orden = models.PositiveIntegerField(default=0)
    activa = models.BooleanField(default=True)

    class Meta:
        ordering = ['orden']
        verbose_name = "Imagen del carrusel"
        verbose_name_plural = "Imágenes del carrusel"

    def __str__(self):
        return self.titulo or f"Imagen {self.orden}"

    def get_youtube_id(self):
        if not self.url_youtube:
            return None
        match = re.search(r'(?:v=|youtu\.be/|embed/)([A-Za-z0-9_-]{11})', self.url_youtube)
        return match.group(1) if match else None
        
class ContenidoInformacion(models.Model):
    titulo_requisitos = models.CharField(max_length=200, default='¿Quiénes pueden donar?')
    texto_requisitos = models.TextField()

    titulo_proceso = models.CharField(max_length=200, default='¿Cómo es el proceso?')
    texto_proceso = models.TextField()

    titulo_donde = models.CharField(max_length=200, default='¿Dónde donar en Rafaela?')
    texto_donde = models.TextField()

    titulo_importancia = models.CharField(max_length=200, default='¿Por qué es importante?')
    texto_importancia = models.TextField()

    titulo_mitos = models.CharField(max_length=200, default='Mitos y verdades')
    texto_mitos = models.TextField()

    titulo_recursos = models.CharField(max_length=200, default='Más información')
    texto_recursos = models.TextField(blank=True)
    link1_texto = models.CharField(max_length=100, default='Ministerio de Salud', blank=True)
    link1_url = models.URLField(default='https://www.argentina.gob.ar/salud/donarsangre', blank=True)
    link2_texto = models.CharField(max_length=100, default='INCUCAI', blank=True)
    link2_url = models.URLField(default='https://www.incucai.gov.ar/index.php/donacion-sangre', blank=True)

    class Meta:
        verbose_name = "Contenido de Información"
        verbose_name_plural = "Contenidos de Información"

    def __str__(self):
        return 'Contenido de la página de información'
    
class PuntoDonacion(models.Model):
    nombre = models.CharField(max_length=200)
    direccion = models.CharField(max_length=300)
    orden = models.PositiveIntegerField(default=0)
    activo = models.BooleanField(default=True)

    class Meta:
        ordering = ['orden']
        verbose_name = "Punto de donación"
        verbose_name_plural = "Puntos de donación"

    def __str__(self):
        return self.nombre
