from django.contrib.auth.models import AbstractUser
from django.db import models
from busquedas.models import LOCALIDADES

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

#agrego algunos campos más a lo q ya tiene django

class Usuario(AbstractUser):
    telefono = models.CharField(max_length=20, blank=True)
    localidad = models.CharField(max_length=100, choices=LOCALIDADES, blank=True)
    grupo_sanguineo = models.CharField(max_length=3, choices=GRUPOS_SANGUINEOS, blank=True)
    es_donante = models.BooleanField(default=False)
    ultima_donacion = models.DateField(blank=True, null=True)
    aviso_disponibilidad_enviado = models.BooleanField(default=False)


