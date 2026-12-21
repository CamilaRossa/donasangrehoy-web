from django.shortcuts import render, redirect
from .forms import RegistroForm, EditarPerfilForm
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from busquedas.models import Busqueda
from datetime import date

def registro(request):
    if request.method == 'POST':
        form = RegistroForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Cuenta creada correctamente! Iniciá sesión.')
            return redirect('/login/')
    else:
        form = RegistroForm()
    return render(request, 'registro.html', {'form': form})

def login_view(request):
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, f'¡Bienvenido/a, {user.username}!')
            return redirect('/')
        else:
            # si las credenciales son incorrectas muestro error
            messages.error(request, 'Usuario o contraseña incorrectos.')
    else:
        form = AuthenticationForm()
    return render(request, 'login.html', {'form': form})

def logout_view(request):
    logout(request)
    messages.success(request, 'Cerraste sesión correctamente.')
    return redirect('/')

@login_required
def perfil(request):
    # traigo solo las busquedas del usuario logueado
    mis_busquedas = Busqueda.objects.filter(usuario=request.user).order_by('-fecha_publicacion')
    return render(request, 'perfil.html', {'mis_busquedas': mis_busquedas})

@login_required
def editar_perfil(request):
    if request.method == 'POST':
        form = EditarPerfilForm(request.POST, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, 'Perfil actualizado correctamente.')
            return redirect('/perfil/')
        else:
            messages.error(request, 'Aún hay datos erróneos.')
    else:
        form = EditarPerfilForm(instance=request.user)
    return render(request, 'editar_perfil.html', {'form': form})

@login_required
def registrar_donacion(request):
    if request.method == 'POST':
        fecha = request.POST.get('fecha_donacion')
        if fecha:
            from datetime import datetime
            try:
                request.user.ultima_donacion = datetime.strptime(fecha, '%Y-%m-%d').date()
            except (ValueError, TypeError):
                messages.error(request, 'La fecha ingresada no es válida.')
                return redirect('/perfil/')
            request.user.aviso_disponibilidad_enviado = False
            messages.success(request, 'Donación registrada correctamente.')
        else:
            request.user.ultima_donacion = None
            request.user.aviso_disponibilidad_enviado = False
            messages.success(request, 'Se eliminó el registro de tu última donación.')
        request.user.save()
    return redirect('/perfil/')

