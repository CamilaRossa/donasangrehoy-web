from django.core.management.base import BaseCommand
from datetime import date, timedelta
from busquedas.models import Busqueda
from usuarios.models import Usuario
from sendgrid import SendGridAPIClient
from sendgrid.helpers.mail import Mail
from django.conf import settings
import ssl
import certifi

ssl._create_default_https_context = lambda: ssl.create_default_context(cafile=certifi.where())

class Command(BaseCommand):
    help = 'Envía recordatorio a donantes que ya pueden volver a donar (3 meses desde su última donación)'

    def handle(self, *args, **options):
        hace_3_meses = date.today() - timedelta(days=90)

        donantes = Usuario.objects.filter(
            es_donante=True,
            ultima_donacion__lte=hace_3_meses,
            aviso_disponibilidad_enviado=False
        )

        enviados = 0
        for donante in donantes:
            if donante.email:
                mensaje = Mail(
                    from_email=settings.EMAIL_FROM,
                    to_emails=donante.email,
                    subject='Buenas noticias! Ya podés volver a donar sangre',
                    html_content=f'''<!DOCTYPE html>
<html lang="es">
<head><meta charset="UTF-8"></head>
<body style="margin:0; padding:0; background:#F5F5F3; font-family:Arial, sans-serif;">
    <table width="100%" cellpadding="0" cellspacing="0" style="background:#F5F5F3; padding:2rem 1rem;">
        <tr>
            <td align="center">
                <table width="600" cellpadding="0" cellspacing="0" style="max-width:600px; width:100%; background:#ffffff; border-radius:8px; overflow:hidden; box-shadow:0 2px 12px rgba(0,0,0,0.08);">
                    <tr>
                        <td style="background:#B82A2A; padding:1.5rem 2rem; text-align:center;">
                            <h1 style="margin:0; color:#ffffff; font-size:1.5rem; font-family:Georgia,serif;">🩸 DonaSangreHOY</h1>
                            <p style="margin:0.25rem 0 0; color:#f7ecec; font-size:0.9rem;">Rafaela, Santa Fe</p>
                        </td>
                    </tr>
                    <tr>
                        <td style="padding:2rem;">
                            <h2 style="margin:0 0 0.5rem; color:#1C1C1C; font-size:1.2rem;">Hola {donante.first_name or donante.username},</h2>
                            <p style="color:#555555; margin:0 0 1.5rem;">Ya pasaron 3 meses desde tu última donación. ¡Ya podés volver a donar sangre y ayudar a quien lo necesite!</p>
                            <p style="color:#555555; margin:0 0 1.5rem;">Vas a recibir nuevamente las alertas de búsquedas compatibles con tu grupo sanguíneo.</p>
                            <div style="text-align:center; margin-top:1.5rem;">
                                <a href="{settings.SITE_URL}/busquedas/" style="background:#B82A2A; color:#ffffff; text-decoration:none; padding:0.75rem 2rem; border-radius:6px; font-weight:600; font-size:0.95rem; display:inline-block;">Ver búsquedas activas</a>
                            </div>
                        </td>
                    </tr>
                    <tr>
                        <td style="background:#1C1C1C; padding:1rem 2rem; text-align:center;">
                            <p style="margin:0; color:#aaa; font-size:0.8rem;"><strong style="color:#fff;">DonaSangreHOY</strong> · Rafaela, Santa Fe · Cada donación salva hasta 4 vidas</p>
                        </td>
                    </tr>
                </table>
            </td>
        </tr>
    </table>
</body>
</html>'''
                )
                try:
                    sg = SendGridAPIClient(settings.SENDGRID_API_KEY)
                    sg.send(mensaje)
                    donante.aviso_disponibilidad_enviado = True
                    donante.save()
                    enviados += 1
                except Exception as e:
                    self.stdout.write(self.style.ERROR(f'Error al enviar a {donante.email}: {e}'))

        self.stdout.write(self.style.SUCCESS(f'Se enviaron {enviados} recordatorios.'))