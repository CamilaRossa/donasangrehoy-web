import re
from django import template
from django.utils.safestring import mark_safe
from django.utils.html import escape

register = template.Library()

@register.filter(name='texto_formateado')
def texto_formateado(texto):
    if not texto:
        return ''
    lineas = [l.strip() for l in texto.split('\n') if l.strip()]
    if not lineas:
        return ''

    es_mitos = all('→' in l for l in lineas)
    es_numerada = all(re.match(r'^\d+[\.\)]\s*', l) for l in lineas)
    es_bullets = all(l.startswith('-') or l.startswith('•') for l in lineas)

    if es_mitos:
        html = '<div class="lista-mitos">'
        for l in lineas:
            partes = l.split('→', 1)
            afirmacion = escape(partes[0].strip().strip('"').strip('“”'))
            respuesta = escape(partes[1].strip()) if len(partes) > 1 else ''
            html += (
                f'<div class="mito-item">'
                f'<span class="mito-afirmacion">“{afirmacion}”</span>'
                f'<span class="mito-respuesta">{respuesta}</span>'
                f'</div>'
            )
        html += '</div>'
        return mark_safe(html)

    if es_numerada:
        html = '<ol class="lista-numerada">'
        for l in lineas:
            contenido = re.sub(r'^\d+[\.\)]\s*', '', l)
            html += f'<li>{escape(contenido)}</li>'
        html += '</ol>'
        return mark_safe(html)

    if es_bullets:
        html = '<ul class="lista-bullets">'
        for l in lineas:
            contenido = l.lstrip('-•').strip()
            html += f'<li>{escape(contenido)}</li>'
        html += '</ul>'
        return mark_safe(html)

    html = ''.join(f'<p>{escape(l)}</p>' for l in lineas)
    return mark_safe(html)