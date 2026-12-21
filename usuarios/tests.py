from django.test import TestCase

from django.test import TestCase, Client
from django.urls import reverse
from datetime import date, timedelta

from usuarios.models import Usuario

URL_REGISTRAR_DONACION = '/perfil/registrar-donacion/'


class RegistrarDonacionTest(TestCase):
    """Tests de registrar_donacion, incluyendo el fix de la fecha inválida (S5)."""

    def setUp(self):
        self.client = Client()
        self.usuario = Usuario.objects.create_user(
            username='donante_test',
            email='donante@test.com',
            password='clave-segura-123',
            es_donante=True,
            grupo_sanguineo='O+',
        )
        self.client.force_login(self.usuario)

    def test_fecha_valida_se_guarda(self):
        fecha = '2026-06-15'
        response = self.client.post(URL_REGISTRAR_DONACION, {'fecha_donacion': fecha})

        self.usuario.refresh_from_db()
        self.assertEqual(self.usuario.ultima_donacion, date(2026, 6, 15))
        self.assertFalse(self.usuario.aviso_disponibilidad_enviado)
        self.assertEqual(response.status_code, 302)

    def test_fecha_invalida_no_rompe_ni_guarda(self):
        """Una fecha malformada no debe tirar 500 ni pisar el dato anterior."""
        self.usuario.ultima_donacion = date(2026, 1, 10)
        self.usuario.save()

        response = self.client.post(URL_REGISTRAR_DONACION, {'fecha_donacion': 'no-es-una-fecha'})

        self.assertEqual(response.status_code, 302)  # redirige, no 500
        self.usuario.refresh_from_db()
        self.assertEqual(self.usuario.ultima_donacion, date(2026, 1, 10))  # dato intacto

    def test_fecha_vacia_borra_el_registro(self):
        self.usuario.ultima_donacion = date(2026, 1, 10)
        self.usuario.save()

        self.client.post(URL_REGISTRAR_DONACION, {'fecha_donacion': ''})

        self.usuario.refresh_from_db()
        self.assertIsNone(self.usuario.ultima_donacion)
        self.assertFalse(self.usuario.aviso_disponibilidad_enviado)

    def test_usuario_no_logueado_no_puede_registrar(self):
        self.client.logout()
        response = self.client.post(URL_REGISTRAR_DONACION, {'fecha_donacion': '2026-06-15'})
        self.assertEqual(response.status_code, 302)  # redirige al login (@login_required)
        self.assertIn('/login', response.url)


class PerfilTest(TestCase):
    """Tests de acceso al perfil."""

    def setUp(self):
        self.client = Client()
        self.usuario = Usuario.objects.create_user(
            username='usuario_test',
            email='usuario@test.com',
            password='clave-segura-123',
        )

    def test_perfil_requiere_login(self):
        response = self.client.get('/perfil/')
        self.assertEqual(response.status_code, 302)
        self.assertIn('/login', response.url)

    def test_perfil_accesible_logueado(self):
        self.client.force_login(self.usuario)
        response = self.client.get('/perfil/')
        self.assertEqual(response.status_code, 200)


class LoginTest(TestCase):
    """Tests de autenticación."""

    def setUp(self):
        self.client = Client()
        self.usuario = Usuario.objects.create_user(
            username='usuario_test',
            email='usuario@test.com',
            password='clave-segura-123',
        )

    def test_login_con_credenciales_correctas(self):
        response = self.client.post('/login/', {
            'username': 'usuario_test',
            'password': 'clave-segura-123',
        })
        self.assertEqual(response.status_code, 302)  # redirige a inicio

    def test_login_con_credenciales_incorrectas(self):
        response = self.client.post('/login/', {
            'username': 'usuario_test',
            'password': 'clave-equivocada',
        })
        self.assertEqual(response.status_code, 200)  # vuelve a mostrar el form con error
