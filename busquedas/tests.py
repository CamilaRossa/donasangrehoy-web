from django.test import TestCase, Client

from datetime import date, timedelta
from unittest.mock import patch
from django.test import TestCase

from usuarios.models import Usuario
from busquedas.models import Busqueda
from busquedas.emails import notificar_donantes, COMPATIBILIDAD_SANGUINEA


class CompatibilidadSanguineaTest(TestCase):
    """verifica que el diccionario de compatibilidad refleje las reglas médicas reales."""

    def test_o_negativo_es_compatible_con_todos_los_grupos(self):
        # O- es donante universal: tiene que aparecer en la lista de compatibles de todos
        for grupo, compatibles in COMPATIBILIDAD_SANGUINEA.items():
            self.assertIn('O-', compatibles)

    def test_ab_positivo_puede_recibir_de_todos(self):
        todos = ['A+', 'A-', 'B+', 'B-', 'AB+', 'AB-', 'O+', 'O-']
        self.assertEqual(sorted(COMPATIBILIDAD_SANGUINEA['AB+']), sorted(todos))

    def test_o_negativo_solo_recibe_de_o_negativo(self):
        self.assertEqual(COMPATIBILIDAD_SANGUINEA['O-'], ['O-'])

    def test_a_positivo_recibe_de_a_y_o(self):
        esperado = ['A+', 'A-', 'O+', 'O-']
        self.assertEqual(sorted(COMPATIBILIDAD_SANGUINEA['A+']), sorted(esperado))


class NotificarDonantesTest(TestCase):
    """verifica que notificar_donantes le mande el email a las personas correctas."""

    def setUp(self):
        # usuario que publica la búsqueda. Es O+ y también donante,
        # para poder probar que no se notifica a sí mismo.
        self.solicitante = Usuario.objects.create_user(
            username='solicitante',
            email='solicitante@test.com',
            grupo_sanguineo='O+',
            es_donante=True,
        )
        self.busqueda = Busqueda.objects.create(
            usuario=self.solicitante,
            titulo='Se necesita sangre',
            grupo_sanguineo='O+',
            hospital='Hospital Rafaela',
        )

    def _crear_donante(self, username, grupo, es_donante=True, ultima_donacion=None):
        return Usuario.objects.create_user(
            username=username,
            email=f'{username}@test.com',
            grupo_sanguineo=grupo,
            es_donante=es_donante,
            ultima_donacion=ultima_donacion,
        )

    def _emails_notificados(self, mock_mail):
        # mail(...) se llama con to_emails=donante.email como argumento por nombre,
        # así que lo sacamos de call.kwargs
        return {llamada.kwargs['to_emails'] for llamada in mock_mail.call_args_list}

    @patch('busquedas.emails.SendGridAPIClient')
    @patch('busquedas.emails.Mail')
    def test_notifica_solo_a_grupos_compatibles(self, mock_mail, mock_sg):
        compatible_op = self._crear_donante('don_op', 'O+')
        compatible_om = self._crear_donante('don_om', 'O-')
        no_compatible = self._crear_donante('don_ap', 'A+')  # A+ no puede donarle a O+

        notificar_donantes(self.busqueda)
        notificados = self._emails_notificados(mock_mail)

        self.assertIn(compatible_op.email, notificados)
        self.assertIn(compatible_om.email, notificados)
        self.assertNotIn(no_compatible.email, notificados)

    @patch('busquedas.emails.SendGridAPIClient')
    @patch('busquedas.emails.Mail')
    def test_no_se_notifica_a_quien_publico_la_busqueda(self, mock_mail, mock_sg):
        notificar_donantes(self.busqueda)
        notificados = self._emails_notificados(mock_mail)
        self.assertNotIn(self.solicitante.email, notificados)

    @patch('busquedas.emails.SendGridAPIClient')
    @patch('busquedas.emails.Mail')
    def test_no_se_notifica_a_usuarios_que_no_son_donantes(self, mock_mail, mock_sg):
        no_donante = self._crear_donante('no_donante', 'O+', es_donante=False)
        notificar_donantes(self.busqueda)
        notificados = self._emails_notificados(mock_mail)
        self.assertNotIn(no_donante.email, notificados)

    @patch('busquedas.emails.SendGridAPIClient')
    @patch('busquedas.emails.Mail')
    def test_no_se_notifica_a_donante_reciente(self, mock_mail, mock_sg):
        # donó hace 30 días, todavía no pasaron los 3 meses de espera
        donante_reciente = self._crear_donante(
            'reciente', 'O+', ultima_donacion=date.today() - timedelta(days=30)
        )
        notificar_donantes(self.busqueda)
        notificados = self._emails_notificados(mock_mail)
        self.assertNotIn(donante_reciente.email, notificados)

    @patch('busquedas.emails.SendGridAPIClient')
    @patch('busquedas.emails.Mail')
    def test_ab_positivo_notifica_a_donantes_de_todos_los_grupos(self, mock_mail, mock_sg):
        busqueda_ab = Busqueda.objects.create(
            usuario=self.solicitante, titulo='x', grupo_sanguineo='AB+', hospital='H'
        )
        grupos = ['A+', 'A-', 'B+', 'B-', 'AB+', 'AB-', 'O+', 'O-']
        donantes = {
            grupo: self._crear_donante(f'don_{i}', grupo)
            for i, grupo in enumerate(grupos)
        }

        notificar_donantes(busqueda_ab)
        notificados = self._emails_notificados(mock_mail)

        for grupo, donante in donantes.items():
            self.assertIn(donante.email, notificados)


class DeficitCompatibilidadTest(TestCase):
    """verifica que el panel de estadísticas cuente correctamente los donantes compatibles."""
    def setUp(self):
        self.client = Client()
        self.staff = Usuario.objects.create_user(
            username='staff_test', email='staff@test.com', password='clave-123',
        )
        self.staff.is_staff = True
        self.staff.save()
        self.client.force_login(self.staff)

        self.solicitante = Usuario.objects.create_user(
            username='solicitante', email='sol@test.com', password='clave-123',
        )

    def _fila_deficit(self, contexto, localidad, grupo):
        for d in contexto['deficit']:
            if d['localidad'] == localidad and d['grupo'] == grupo:
                return d
        return None

    def test_donante_compatible_evita_deficit(self):
        
        Busqueda.objects.create(
            usuario=self.solicitante, grupo_sanguineo='O+',
            hospital='Hosp', localidad='Rafaela', activa=True,
        )
        Usuario.objects.create_user(
            username='donante_oneg', email='oneg@test.com', password='clave-123',
            es_donante=True, grupo_sanguineo='O-', localidad='Rafaela',
            ultima_donacion=None,
        )

        response = self.client.get('/panel-estadisticas/')
        fila = self._fila_deficit(response.context, 'Rafaela', 'O+')

        self.assertIsNone(fila)

    def test_grupo_incompatible_no_cuenta(self):
        Busqueda.objects.create(
            usuario=self.solicitante, grupo_sanguineo='O-',
            hospital='Hosp', localidad='Rafaela', activa=True,
        )
        Usuario.objects.create_user(
            username='donante_apos', email='apos@test.com', password='clave-123',
            es_donante=True, grupo_sanguineo='A+', localidad='Rafaela',
            ultima_donacion=None,
        )

        response = self.client.get('/panel-estadisticas/')
        fila = self._fila_deficit(response.context, 'Rafaela', 'O-')

        self.assertIsNotNone(fila)
        self.assertEqual(fila['donantes_zona'], 0)
        self.assertTrue(fila['deficit_zonal'])

    def test_donante_reciente_no_cuenta(self):
        Busqueda.objects.create(
            usuario=self.solicitante, grupo_sanguineo='O+',
            hospital='Hosp', localidad='Rafaela', activa=True,
        )
        Usuario.objects.create_user(
            username='donante_reciente', email='reciente@test.com', password='clave-123',
            es_donante=True, grupo_sanguineo='O+', localidad='Rafaela',
            ultima_donacion=date.today() - timedelta(days=30),
        )

        response = self.client.get('/panel-estadisticas/')
        fila = self._fila_deficit(response.context, 'Rafaela', 'O+')

        self.assertIsNotNone(fila)
        self.assertEqual(fila['donantes_zona'], 0)
        self.assertTrue(fila['deficit_zonal'])

    def test_cobertura_local_vs_zonal(self):
        Busqueda.objects.create(
            usuario=self.solicitante, grupo_sanguineo='O+',
            hospital='Hosp', localidad='Rafaela', activa=True,
        )
        Usuario.objects.create_user(
            username='donante_sunchales', email='sun@test.com', password='clave-123',
            es_donante=True, grupo_sanguineo='O+', localidad='Sunchales',
            ultima_donacion=None,
        )

        response = self.client.get('/panel-estadisticas/')
        fila = self._fila_deficit(response.context, 'Rafaela', 'O+')

        self.assertIsNotNone(fila)
        self.assertEqual(fila['donantes_zona'], 1)
        self.assertEqual(fila['donantes_local'], 0)
        self.assertFalse(fila['deficit_zonal'])
        self.assertTrue(fila['sin_cobertura_local'])