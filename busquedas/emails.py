from sendgrid import SendGridAPIClient
from sendgrid.helpers.mail import Mail
from django.conf import settings
from usuarios.models import Usuario
import ssl
import certifi
from datetime import date, timedelta
from django.db import models
import html


COMPATIBILIDAD_SANGUINEA = {
    'A+':  ['A+', 'A-', 'O+', 'O-'],
    'A-':  ['A-', 'O-'],
    'B+':  ['B+', 'B-', 'O+', 'O-'],
    'B-':  ['B-', 'O-'],
    'AB+': ['A+', 'A-', 'B+', 'B-', 'AB+', 'AB-', 'O+', 'O-'],
    'AB-': ['A-', 'B-', 'AB-', 'O-'],
    'O+':  ['O+', 'O-'],
    'O-':  ['O-'],
}

ssl._create_default_https_context = lambda: ssl.create_default_context(cafile=certifi.where())


#trae a los donantes que nunca donaron o que su útlima donación fue hace más de 90 días y les manda notificación por correo
def notificar_donantes(busqueda, grupos_ya_notificados=None):
    hace_3_meses = date.today() - timedelta(days=90)
    #trae los usuarios cuyo grupo sanguíneo esté dentro de la lista, es decir, los que sean compatibles
    grupos_compatibles = COMPATIBILIDAD_SANGUINEA.get(busqueda.grupo_sanguineo, [])

    # si venimos de una edición, salteo a los que ya fueron notificados con el grupo anterior
    if grupos_ya_notificados:
        grupos_compatibles = [g for g in grupos_compatibles if g not in grupos_ya_notificados]

    # si no quedó ningún grupo nuevo, no hay a quién notificar
    if not grupos_compatibles:
        return

    donantes = Usuario.objects.filter(
    es_donante=True,
    grupo_sanguineo__in=grupos_compatibles
    ).exclude(id=busqueda.usuario.id).filter(
    models.Q(ultima_donacion__isnull=True) | models.Q(ultima_donacion__lte=hace_3_meses)
    )

    hospital_seguro = html.escape(busqueda.hospital)
    localidad_segura = html.escape(busqueda.localidad or "Rafaela")
    mensaje_seguro = html.escape(busqueda.mensaje) if busqueda.mensaje else ''

    for donante in donantes:
        if donante.email:
            mensaje = Mail(
                from_email=settings.EMAIL_FROM,
                to_emails=donante.email,
                subject=f'Se necesita sangre {busqueda.grupo_sanguineo} en {busqueda.localidad or "Rafaela"}',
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
                            <p style="color:#555555; margin:0 0 1.5rem;">Se publicó una nueva búsqueda de sangre compatible con tu grupo sanguíneo.</p>
                            <div style="text-align:center; margin-bottom:1.5rem;">
                                <span style="background:#B82A2A; color:#fff; font-size:1.5rem; font-weight:700; padding:0.4rem 1.25rem; border-radius:20px;">{busqueda.grupo_sanguineo}</span>
                            </div>
                            <table width="100%" cellpadding="0" cellspacing="0" style="background:#F5F5F3; border-radius:6px; padding:1rem;">
                                <tr><td style="padding:0.4rem 1rem;"><strong style="color:#1C1C1C;">Hospital:</strong> <span style="color:#555;">{hospital_seguro}</span></td></tr>
                                <tr><td style="padding:0.4rem 1rem;"><strong style="color:#1C1C1C;">Localidad:</strong> <span style="color:#555;">{localidad_segura}</span></td></tr>
                                {f'<tr><td style="padding:0.4rem 1rem;"><strong style="color:#1C1C1C;">Mensaje:</strong> <span style="color:#555;">{mensaje_seguro}</span></td></tr>' if mensaje_seguro else ''}
                            </table>
                            <div style="text-align:center; margin-top:1.5rem;">
                                <a href="{settings.SITE_URL}/busquedas/{busqueda.id}/" style="background:#B82A2A; color:#ffffff; text-decoration:none; padding:0.75rem 2rem; border-radius:6px; font-weight:600; font-size:0.95rem; display:inline-block;">Ver búsqueda completa</a>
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
            except Exception as e:
                print(f'Error al enviar email a {donante.email}: {e}')