"""
URL configuration for config project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import include, path, re_path
from django.views.static import serve
from busquedas.views import editar_imagen_carrusel, editar_informacion, editar_inicio, editar_punto_donacion, eliminar_imagen_carrusel, eliminar_punto_donacion, gestionar_carrusel, gestionar_puntos_donacion, inicio, busquedas_activas, nueva_busqueda, editar_busqueda, cerrar_busqueda, informacion, detalle_busqueda, eliminar_busqueda, panel_administracion, panel_estadisticas
from usuarios.views import registro, login_view, logout_view, perfil, editar_perfil, registrar_donacion
from django.conf import settings


urlpatterns = [
    path('admin/', admin.site.urls),
    path('', inicio, name='inicio'),
    path('busquedas/', busquedas_activas, name='busquedas'),
    path('registro/', registro, name='registro'),
    path('login/', login_view, name='login'),
    path('logout/', logout_view, name='logout'),
    path('perfil/', perfil, name='perfil'),
    path('perfil/editar/', editar_perfil, name='editar_perfil'),
    path('busquedas/nueva/', nueva_busqueda, name='nueva_busqueda'),
    path('busquedas/<int:id>/editar/', editar_busqueda, name='editar_busqueda'),
    path('busquedas/<int:id>/cerrar/', cerrar_busqueda, name='cerrar_busqueda'),
    path('accounts/', include('allauth.urls')),
    path('informacion/', informacion, name='informacion'),
    path('busquedas/<int:id>/', detalle_busqueda, name='detalle_busqueda'),
    path('busquedas/<int:id>/eliminar/', eliminar_busqueda, name='eliminar_busqueda'),
    path('perfil/registrar-donacion/', registrar_donacion, name='registrar_donacion'),
    path('panel-estadisticas/', panel_estadisticas, name='panel_estadisticas'),
    path('panel-administracion/', panel_administracion, name='panel_administracion'),
    path('panel-administracion/inicio/', editar_inicio, name='editar_inicio'),
    path('panel-administracion/informacion/', editar_informacion, name='editar_informacion'),
    path('panel-administracion/carrusel/', gestionar_carrusel, name='gestionar_carrusel'),
    path('panel-administracion/carrusel/nueva/', editar_imagen_carrusel, name='agregar_imagen_carrusel'),   
    path('panel-administracion/carrusel/<int:id>/editar/', editar_imagen_carrusel, name='editar_imagen_carrusel'),
    path('panel-administracion/carrusel/<int:id>/eliminar/', eliminar_imagen_carrusel, name='eliminar_imagen_carrusel'),
    path('panel-administracion/puntos-donacion/', gestionar_puntos_donacion, name='gestionar_puntos_donacion'),
    path('panel-administracion/puntos-donacion/nuevo/', editar_punto_donacion, name='agregar_punto_donacion'),
    path('panel-administracion/puntos-donacion/<int:id>/editar/', editar_punto_donacion, name='editar_punto_donacion'),
    path('panel-administracion/puntos-donacion/<int:id>/eliminar/', eliminar_punto_donacion, name='eliminar_punto_donacion'),
]

