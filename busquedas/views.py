from django.shortcuts import render, redirect, get_object_or_404
from .models import ContenidoInicio, Busqueda, ImagenCarrusel, ContenidoInformacion, GRUPOS_SANGUINEOS,LOCALIDADES, PuntoDonacion
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .forms import BusquedaForm, ContenidoInicioForm, ContenidoInformacionForm, ImagenCarruselForm, PuntoDonacionForm
from .emails import COMPATIBILIDAD_SANGUINEA, notificar_donantes
from django.contrib.admin.views.decorators import staff_member_required
from django.db.models import Count, Q
from datetime import date, timedelta
from django.db.models.functions import TruncMonth
from usuarios.models import Usuario

def inicio(request):
    contenido = ContenidoInicio.objects.first()
    imagenes = ImagenCarrusel.objects.filter(activa=True)
    return render(request, 'inicio.html', {'contenido': contenido, 'imagenes': imagenes})

def busquedas_activas(request):
    busquedas = Busqueda.objects.filter(activa=True)

    grupo = request.GET.get('grupo')
    localidad = request.GET.get('localidad')
    orden = request.GET.get('orden', '-fecha_publicacion')

    if grupo:
        busquedas = busquedas.filter(grupo_sanguineo=grupo)
    if localidad:
        busquedas = busquedas.filter(localidad__icontains=localidad)

    if orden not in ['fecha_publicacion', '-fecha_publicacion']:
        orden = '-fecha_publicacion'

    busquedas = busquedas.order_by(orden)

    return render(request, 'busquedas.html', {
        'busquedas': busquedas,
        'grupos': GRUPOS_SANGUINEOS,
        'grupo_seleccionado': grupo or '',
        'localidad_ingresada': localidad or '',
        'orden_seleccionado': orden,
    })

def informacion(request):
    contenido = ContenidoInformacion.objects.first()
    puntos_donacion = PuntoDonacion.objects.filter(activo=True).order_by('orden')
    return render(request, 'informacion.html', {'contenido': contenido, 'puntos_donacion': puntos_donacion})

@login_required
def nueva_busqueda(request):
    if request.method == 'POST':
        form = BusquedaForm(request.POST)
        if form.is_valid():
            busqueda = form.save(commit=False)
            # asigno el usuario antes de guardar definitivamente
            busqueda.usuario = request.user
            busqueda.save()
            notificar_donantes(busqueda)
            messages.success(request, 'Búsqueda publicada correctamente! Se notificó a los donantes.')
            return redirect('/perfil/')
        else:
            messages.error(request, 'Corregí los errores del formulario.')
    else:
        form = BusquedaForm()
    return render(request, 'nueva_busqueda.html', {'form': form})

@login_required
def editar_busqueda(request, id):
    # verifico que la busqueda pertenezca al usuario logueado y esté activa
    busqueda = get_object_or_404(Busqueda, id=id, usuario=request.user)
    if not busqueda.activa:
        messages.error(request, 'No se puede editar una búsqueda que ya está cerrada.')
        return redirect('/perfil/')
    if request.method == 'POST':
        grupo_anterior = busqueda.grupo_sanguineo
        localidad_anterior = busqueda.localidad
        form = BusquedaForm(request.POST, instance=busqueda)
        if form.is_valid():
            form.save()
            # solo dispara de vuelta el correo si cambió el grupo sanguíneo o la localidad
            # DESPUÉS
            if busqueda.grupo_sanguineo != grupo_anterior or busqueda.localidad != localidad_anterior:
                # los donantes ya notificados con el grupo anterior no vuelven a recibir el mail
                grupos_ya_notificados = COMPATIBILIDAD_SANGUINEA.get(grupo_anterior, [])
                notificar_donantes(busqueda, grupos_ya_notificados=grupos_ya_notificados)
                messages.success(request, 'Búsqueda actualizada correctamente. Se notificó a los nuevos donantes compatibles.')
            else:
                messages.success(request, 'Búsqueda actualizada correctamente.')
            return redirect('/perfil/')
        else:
            messages.error(request, 'Corregí los errores del formulario.')
    else:
        form = BusquedaForm(instance=busqueda)
    return render(request, 'editar_busqueda.html', {'form': form, 'busqueda': busqueda})

@login_required
def cerrar_busqueda(request, id):
    busqueda = get_object_or_404(Busqueda, id=id, usuario=request.user)
    if request.method == 'POST':
        busqueda.activa = False
        busqueda.save()
        messages.success(request, 'La búsqueda fue cerrada correctamente.')
    return redirect('/perfil/')

def detalle_busqueda(request, id):
    busqueda = get_object_or_404(Busqueda, id=id)
    if not busqueda.activa:
        return render(request, 'busqueda_cerrada.html')
    return render(request, 'detalle_busqueda.html', {'busqueda': busqueda})

@login_required
def eliminar_busqueda(request, id):
    busqueda = get_object_or_404(Busqueda, id=id, usuario=request.user)
    if request.method == 'POST':
        busqueda.delete()
        messages.success(request, 'Búsqueda eliminada correctamente.')
        return redirect('/perfil/')
    return redirect('/perfil/')

@staff_member_required
def panel_estadisticas(request):
    # filtros desde la URL (?grupo=O-&localidad=Rafaela)
    grupo_filtro = request.GET.get('grupo', '')
    localidad_filtro = request.GET.get('localidad', '')

    busquedas = Busqueda.objects.all()
    if grupo_filtro:
        busquedas = busquedas.filter(grupo_sanguineo=grupo_filtro)
    if localidad_filtro:
        busquedas = busquedas.filter(localidad=localidad_filtro)

    # totales generales
    total_busquedas = busquedas.count()
    activas = busquedas.filter(activa=True).count()
    cerradas = busquedas.filter(activa=False).count()
    tasa_resolucion = round((cerradas / total_busquedas) * 100) if total_busquedas > 0 else 0

    # grupos más solicitados
    grupos_solicitados = list(
        busquedas.values('grupo_sanguineo')
        .annotate(cantidad=Count('id'))
        .order_by('-cantidad')
    )
    max_grupo = max([g['cantidad'] for g in grupos_solicitados], default=1)
    for g in grupos_solicitados:
        g['porcentaje'] = round((g['cantidad'] / max_grupo) * 100) if max_grupo else 0

    # estacionalidad (últimos 6 meses)
    seis_meses_atras = date.today() - timedelta(days=180)
    busquedas_por_mes = list(
        busquedas.filter(fecha_publicacion__gte=seis_meses_atras)
        .annotate(mes=TruncMonth('fecha_publicacion'))
        .values('mes')
        .annotate(cantidad=Count('id'))
        .order_by('mes')
    )
    max_mes = max([m['cantidad'] for m in busquedas_por_mes], default=1)
    for m in busquedas_por_mes:
        m['nombre_mes'] = m['mes'].strftime('%b')
        m['altura'] = round((m['cantidad'] / max_mes) * 100) if max_mes else 0

    # déficit por localidad y grupo
    busquedas_activas_qs = Busqueda.objects.filter(activa=True).exclude(localidad='')
    if grupo_filtro:
        busquedas_activas_qs = busquedas_activas_qs.filter(grupo_sanguineo=grupo_filtro)
    if localidad_filtro:
        busquedas_activas_qs = busquedas_activas_qs.filter(localidad=localidad_filtro)

    busquedas_por_loc_grupo = {
        (b['localidad'], b['grupo_sanguineo']): b['cantidad']
        for b in busquedas_activas_qs.values('localidad', 'grupo_sanguineo').annotate(cantidad=Count('id'))
    }

    # los donantes se traen sin filtrar por grupo ni localidad, pero SÍ se excluye
    # a quienes donaron hace menos de 3 meses: hoy no pueden volver a donar, así que
    # no cuentan como "disponibles"
    hace_3_meses = date.today() - timedelta(days=90)
    donantes_qs = Usuario.objects.filter(es_donante=True).filter(
        Q(ultima_donacion__isnull=True) | Q(ultima_donacion__lte=hace_3_meses)
    )

    # donantes por (localidad, grupo) -> cobertura LOCAL
    donantes_por_loc_grupo = {
        (d['localidad'], d['grupo_sanguineo']): d['cantidad']
        for d in donantes_qs.exclude(localidad='').values('localidad', 'grupo_sanguineo').annotate(cantidad=Count('id'))
    }

    # donantes por grupo en toda la zona -> cobertura ZONA
    # (las notificaciones por email no filtran por localidad, así que estos son
    #  los donantes que realmente reciben el aviso de esta búsqueda)
    donantes_por_grupo = {
        d['grupo_sanguineo']: d['cantidad']
        for d in donantes_qs.values('grupo_sanguineo').annotate(cantidad=Count('id'))
    }

    deficit = []
    for clave, cant_busquedas in busquedas_por_loc_grupo.items():
        localidad, grupo = clave
        grupos_compatibles = COMPATIBILIDAD_SANGUINEA.get(grupo, [grupo])

        donantes_local = sum(donantes_por_loc_grupo.get((localidad, g), 0) for g in grupos_compatibles)
        donantes_zona = sum(donantes_por_grupo.get(g, 0) for g in grupos_compatibles)

        deficit_zonal = cant_busquedas > donantes_zona          # no alcanza ni en toda la zona
        sin_cobertura_local = cant_busquedas > donantes_local   # hay en la zona, pero no cerca

        if deficit_zonal or sin_cobertura_local:
            deficit.append({
                'localidad': localidad,
                'grupo': grupo,
                'busquedas': cant_busquedas,
                'donantes_local': donantes_local,
                'donantes_zona': donantes_zona,
                'deficit_zonal': deficit_zonal,
                'sin_cobertura_local': sin_cobertura_local,
            })

    # primero los déficit por zona (más graves), después los de cobertura local
    deficit.sort(key=lambda x: (x['deficit_zonal'], x['busquedas'] - x['donantes_zona']), reverse=True)

    # donantes dormidos
    donantes_base_qs = Usuario.objects.filter(es_donante=True)
    if localidad_filtro:
        donantes_base_qs = donantes_base_qs.filter(localidad=localidad_filtro)
    if grupo_filtro:
        donantes_base_qs = donantes_base_qs.filter(grupo_sanguineo=grupo_filtro)

    donantes_dormidos = donantes_base_qs.filter(
        Q(ultima_donacion__isnull=True) | Q(ultima_donacion__lte=hace_3_meses)
    )

    total_donantes = donantes_base_qs.count()
    nunca_donaron = donantes_dormidos.filter(ultima_donacion__isnull=True).count()
    total_dormidos = donantes_dormidos.count()
    porcentaje_dormidos = round((total_dormidos / total_donantes) * 100) if total_donantes > 0 else 0

    # opciones para los filtros
    # siempre los 8 grupos, existan o no búsquedas de ese tipo
    grupos_disponibles = [g[0] for g in GRUPOS_SANGUINEOS]
    # las opciones salen de los choices del modelo, no de los datos existentes:
    # así se puede filtrar por un grupo/localidad aunque todavía no haya búsquedas de ese tipo
    grupos_disponibles = [g[0] for g in GRUPOS_SANGUINEOS]
    localidades_disponibles = [l[0] for l in LOCALIDADES]

    contexto = {
        'total_busquedas': total_busquedas,
        'activas': activas,
        'cerradas': cerradas,
        'tasa_resolucion': tasa_resolucion,
        'grupos_solicitados': grupos_solicitados,
        'busquedas_por_mes': busquedas_por_mes,
        'deficit': deficit,
        'total_dormidos': total_dormidos,
        'nunca_donaron': nunca_donaron,
        'porcentaje_dormidos': porcentaje_dormidos,
        'grupos_disponibles': grupos_disponibles,
        'localidades_disponibles': localidades_disponibles,
        'grupo_filtro': grupo_filtro,
        'localidad_filtro': localidad_filtro,
    }
    return render(request, 'panel_estadisticas.html', contexto)

@staff_member_required
def panel_administracion(request):
    return render(request, 'panel_administracion.html')

@staff_member_required
def editar_inicio(request):
    contenido, creado = ContenidoInicio.objects.get_or_create(pk=1)
    if request.method == 'POST':
        form = ContenidoInicioForm(request.POST, instance=contenido)
        if form.is_valid():
            form.save()
            messages.success(request, 'Contenido de Inicio actualizado.')
            return redirect('editar_inicio')
    else:
        form = ContenidoInicioForm(instance=contenido)
    return render(request, 'editar_inicio.html', {'form': form})

@staff_member_required
def editar_informacion(request):
    contenido, creado = ContenidoInformacion.objects.get_or_create(pk=1)
    if request.method == 'POST':
        form = ContenidoInformacionForm(request.POST, instance=contenido)
        if form.is_valid():
            form.save()
            messages.success(request, 'Contenido de Información actualizado.')
            return redirect('editar_informacion')
    else:
        form = ContenidoInformacionForm(instance=contenido)
    return render(request, 'editar_informacion.html', {'form': form})

@staff_member_required
def gestionar_carrusel(request):
    imagenes = ImagenCarrusel.objects.all().order_by('orden')
    return render(request, 'gestionar_carrusel.html', {'imagenes': imagenes})

@staff_member_required
def editar_imagen_carrusel(request, id=None):
    if id:
        imagen = get_object_or_404(ImagenCarrusel, pk=id)
    else:
        imagen = None

    if request.method == 'POST':
        form = ImagenCarruselForm(request.POST, request.FILES, instance=imagen)
        if form.is_valid():
            form.save()
            messages.success(request, 'Imagen guardada correctamente.')
            return redirect('gestionar_carrusel')
    else:
        form = ImagenCarruselForm(instance=imagen)
    return render(request, 'editar_imagen_carrusel.html', {'form': form, 'imagen': imagen})

@staff_member_required
def eliminar_imagen_carrusel(request, id):
    imagen = get_object_or_404(ImagenCarrusel, pk=id)
    if request.method == 'POST':
        imagen.delete()
        messages.success(request, 'Imagen eliminada.')
        return redirect('gestionar_carrusel')
    return render(request, 'eliminar_imagen_carrusel.html', {'imagen': imagen})

@staff_member_required
def gestionar_puntos_donacion(request):
    puntos = PuntoDonacion.objects.all().order_by('orden')
    return render(request, 'gestionar_puntos_donacion.html', {'puntos': puntos})

@staff_member_required
def editar_punto_donacion(request, id=None):
    if id:
        punto = get_object_or_404(PuntoDonacion, pk=id)
    else:
        punto = None

    if request.method == 'POST':
        form = PuntoDonacionForm(request.POST, instance=punto)
        if form.is_valid():
            form.save()
            messages.success(request, 'Punto de donación guardado correctamente.')
            return redirect('gestionar_puntos_donacion')
    else:
        form = PuntoDonacionForm(instance=punto)
    return render(request, 'editar_punto_donacion.html', {'form': form, 'punto': punto})

@staff_member_required
def eliminar_punto_donacion(request, id):
    punto = get_object_or_404(PuntoDonacion, pk=id)
    if request.method == 'POST':
        punto.delete()
        messages.success(request, 'Punto de donación eliminado.')
        return redirect('gestionar_puntos_donacion')
    return render(request, 'eliminar_punto_donacion.html', {'punto': punto})