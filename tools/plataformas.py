"""
QUÉ LLEVA CADA PLATAFORMA — una entrada por plataforma, nada mezclado.

Pedido de Vic (10-12-2026): *"el capítulo uno debería estar dividido en segmentos, uno para
YouTube con su título y su caption, otro para Spotify con su dibujo y su texto, lo mismo para
Apple, y mañana si agregamos otro más debería ser modular; hoy está todo mezclado"*.

Acá está la regla de cada una. `publicacion-episodio.py` arma lo COMÚN del episodio (título
corto, resumen, capítulos con sus minutos reales) y cada plataforma lo traduce a lo suyo.
**Agregar una plataforma mañana es agregar una entrada en PLATAFORMAS y nada más.**

Cómo se publica en cada una (verificado el 10-12-2026):
  · YouTube  → por API. La app puede subir video, miniatura, textos y FECHA PROGRAMADA.
               Falta que Vic autorice la cuenta del podcast (permiso `youtube.upload`).
  · Spotify  → A MANO. No existe API pública para publicar en Spotify for Creators; se sube
               en su panel, que tiene su propio programador de fecha. La app deja todo listo
               para pegar.
  · Apple    → NADA. Lee el feed RSS que genera Spotify. No se carga nada aparte.
"""

from __future__ import annotations

import re

# ---------------------------------------------------------------- utilidades

def sin_marca(titulo: str) -> str:
    """Quita el «| Detrás del Cartel» del final.

    En YouTube el nombre del programa en el título SIRVE: el video aparece suelto en el
    buscador y en «sugeridos», fuera de todo contexto. En Spotify y Apple el episodio vive
    SIEMPRE dentro del programa, con el nombre arriba: repetirlo es ocupar lugar con algo
    que el oyente ya está viendo.
    """
    return re.sub(r'\s*\|\s*Detrás del Cartel\s*$', '', titulo).strip()


def sin_numero(titulo: str) -> str:
    """Quita el «#1 · » del principio.

    En Spotify y Apple el número de episodio es un campo aparte del RSS, y la app lo muestra
    como «Ep. 1» por su cuenta. Repetirlo adentro del título es decir dos veces lo mismo.
    En YouTube no hay tal campo: ahí el «#1 · » es la única forma de que se vea el orden.
    """
    return re.sub(r'^#\d+\s*·\s*', '', titulo).strip()


def a_html(lineas: list[str]) -> str:
    """Las notas del episodio en el HTML básico que acepta Spotify (y que copia al RSS)."""
    partes = []
    for bloque in lineas:
        if not bloque.strip():
            continue
        partes.append('<p>' + bloque.replace('\n', '<br>') + '</p>')
    return '\n'.join(partes)


# ------------------------------------------------------- una por plataforma

def _youtube(c: dict) -> dict:
    descripcion = '\n'.join([
        c['resumen'],
        '',
        'Detrás del Cartel — el lado B del mercado inmobiliario.',
        'Con Daniel Bryn y Víctor Miascovsky.',
        '',
        'Escuchalo también en Spotify y en Apple Podcasts: https://detrasdelcartel.com',
        '',
        'CAPÍTULOS',
        # 🔴 Los minutos acá SÍ: en YouTube es lo que crea los hipervínculos de la barra.
        *[f'{x["tiempo"]} {x["titulo"]}' for x in c['capitulos']],
    ])
    return {
        'titulo': {'valor': c['titulo'], 'limite': 100},
        'descripcion': {'valor': descripcion, 'limite': 5000},
        'etiquetas': {'valor': c['etiquetas'], 'limite': 500, 'nota': 'suman 500 caracteres entre todas'},
        'imagen': {'valor': c['imagenes']['rectangular'], 'nota': 'miniatura 1280×720'},
        'subtitulos': {'valor': 'subtitulos.srt'},
        'lista_de_reproduccion': {'valor': 'Detrás del Cartel',
                                  'nota': 'marcada como podcast: entra en YouTube Music'},
        'idioma': {'valor': 'Español (Argentina)'},
        'publico_infantil': {'valor': 'No, no es para niños'},
        'fecha': {'valor': c.get('estreno'), 'nota': 'se programa por API junto con la subida'},
    }


def _spotify(c: dict) -> dict:
    return {
        'titulo': {'valor': sin_numero(sin_marca(c['titulo'])),
                   'nota': 'sin «| Detrás del Cartel» (el programa ya es la carpeta) y sin '
                           '«#1 ·» (el número va en su propio campo, acá abajo)'},
        'descripcion': {'valor': a_html([
            c['resumen'],
            'Detrás del Cartel — el lado B del mercado inmobiliario.\n'
            'Con Daniel Bryn y Víctor Miascovsky.',
            'Mirá el episodio en video y escuchalo en todas las plataformas: '
            '<a href="https://detrasdelcartel.com">detrasdelcartel.com</a>',
        ]), 'nota': 'HTML básico (p, br, listas, enlaces https). 🔴 SIN los minutos de los '
                    'capítulos: acá no crean hipervínculos y sólo ensucian'},
        'imagen': {'valor': c['imagenes']['cuadrada'],
                   'nota': 'portada cuadrada del episodio (si falta, hereda la del programa)'},
        'temporada': {'valor': 1},
        'numero_de_episodio': {'valor': int(c['episodio'])},
        'explicito': {'valor': 'No'},
        'fecha': {'valor': c.get('estreno'),
                  'nota': '🔴 se programa A MANO en el panel de Spotify: no hay API'},
    }


def _apple(c: dict) -> dict:
    return {
        'nada_que_cargar': {
            'valor': 'Apple lee el feed RSS que genera Spotify.',
            'nota': 'Del RSS toma el título, la descripción, la fecha, el audio y la portada '
                    'del episodio. Lo que se carga en Spotify es lo que sale acá: no hay forma '
                    'de poner algo distinto.',
        },
        'tarda': {'valor': 'unas horas desde que se publica en Spotify'},
        'una_vez_en_la_vida': {
            'valor': 'Dar de alta el programa en Apple Podcasts Connect pegando el feed RSS. '
                     'Se hace UNA vez, con el primer episodio ya publicado.',
        },
    }


# ------------------------------------------------------------------ catálogo

PLATAFORMAS = [
    {
        'id': 'youtube',
        'nombre': 'YouTube',
        'imagen': 'rectangular',
        'publica': 'api',
        'estado': 'falta autorizar la cuenta del podcast (permiso youtube.upload). '
                  'Hoy el botón abre YouTube Studio y se carga a mano.',
        'armar': _youtube,
    },
    {
        'id': 'spotify',
        'nombre': 'Spotify',
        'imagen': 'cuadrada',
        'publica': 'a_mano',
        'estado': 'no existe API pública para publicar. Se sube en creators.spotify.com, que '
                  'tiene su propio programador de fecha.',
        'armar': _spotify,
    },
    {
        'id': 'apple',
        'nombre': 'Apple Podcasts',
        'imagen': 'cuadrada',
        'publica': 'hereda',
        'estado': 'no se carga nada: lee el feed RSS de Spotify.',
        'armar': _apple,
    },
]


def armar_todas(comun: dict) -> dict:
    """Lo común del episodio traducido a lo que lleva cada plataforma."""
    return {
        p['id']: {
            'nombre': p['nombre'],
            'publica': p['publica'],
            'estado': p['estado'],
            'imagen_que_usa': p['imagen'],
            'campos': p['armar'](comun),
        }
        for p in PLATAFORMAS
    }
