from django.contrib import admin
from .models import Busqueda, ContenidoInicio, ImagenCarrusel, ContenidoInformacion, PuntoDonacion

admin.site.register(PuntoDonacion)

@admin.register(Busqueda)
class BusquedaAdmin(admin.ModelAdmin):
    list_display = ('titulo', 'grupo_sanguineo', 'hospital', 'fecha_publicacion', 'activa')
    list_filter = ('grupo_sanguineo', 'activa')
    search_fields = ('titulo', 'hospital', 'localidad')
    
@admin.register(ContenidoInicio)
class ContenidoInicioAdmin(admin.ModelAdmin):
    list_display = ('titulo_principal', 'descripcion_principal')

@admin.register(ImagenCarrusel)
class ImagenCarruselAdmin(admin.ModelAdmin):
    list_display = ('titulo', 'orden', 'activa')
    list_editable = ('orden', 'activa')

@admin.register(ContenidoInformacion)
class ContenidoInformacionAdmin(admin.ModelAdmin):
    list_display = ('titulo_requisitos',)    

