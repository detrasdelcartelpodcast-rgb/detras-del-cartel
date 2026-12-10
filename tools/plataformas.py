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

    Se lleva también el número final («| Detrás del Cartel #1»). Decidido con Vic el
    10-12-2026: el número va al FINAL del título y no al principio, porque en el celular
    YouTube corta alrededor de los 40 caracteres y los cinco del «#1 · » se comían el gancho.
    En Spotify y Apple ese número ya tiene su propio campo.
    """
    return re.sub(r'\s*\|\s*Detrás del Cartel(\s*#\d+)?\s*$', '', titulo).strip()


def sin_numero(titulo: str) -> str:
    """Quita el «#1 · » del principio.

    En Spotify y Apple el número de episodio es un campo aparte del RSS, y la app lo muestra
    como «Ep. 1» por su cuenta. Repetirlo adentro del título es decir dos veces lo mismo.
    En YouTube no hay tal campo: ahí el «#1 · » es la única forma de que se vea el orden.
    """
    return re.sub(r'^#\d+\s*·\s*', '', titulo).strip()


# 🔴 Regla vigente (Vic, 28-11-2026): NI comillas angulares («») NI raya larga (—) en
# ningún texto que se publique: son las dos señales que delatan un texto escrito por una IA.
# Dentro del código y de los comentarios da igual; acá hablamos de lo que sale publicado.
SIGNOS_PROHIBIDOS = ('«', '»', '—')


def sin_signos_de_ia(texto: str) -> str:
    return texto.replace('«', '"').replace('»', '"').replace('—', '·')


def a_html(lineas: list[str]) -> str:
    """Las notas del episodio en el HTML básico que acepta Spotify (y que copia al RSS)."""
    partes = []
    for bloque in lineas:
        if not bloque.strip():
            continue
        partes.append('<p>' + bloque.replace('\n', '<br>') + '</p>')
    return '\n'.join(partes)


# ------------------------------------------------------- una por plataforma

def _consultas_y_mitos(c: dict) -> list[str]:
    """
    El cuerpo con el texto que se busca. Decidido con Vic el 10-12-2026: el nombre del
    capítulo se corta en pantalla, así que queda corto; la explicación va acá, donde hay
    5.000 caracteres y donde YouTube busca coincidencias. Google además puede sacar de los
    minutos de la descripción los «momentos clave» que muestra en el buscador.

    🔴 Las preguntas y los mitos van TEXTUALES de la escaleta: es lo que se leyó al aire.
    La respuesta es lo único redactado, y sale de `ajustes.json`; mientras no esté escrita,
    van los apuntes de la escaleta marcados como borrador, nunca como si fueran lo dicho.
    """
    partes = []
    if c.get('consultas'):
        partes += ['', 'LAS CONSULTAS QUE RESPONDIMOS']
        for x in c['consultas']:
            partes.append(f'"{x["pregunta"]}"')
            if x.get('respuesta'):
                partes.append(f'→ {x["respuesta"]}')
            elif x.get('apuntes'):
                partes.append('→ [BORRADOR, sale de la escaleta y hay que redactarlo] '
                              + ' · '.join(x['apuntes'][:3]))
            partes.append('')
    if c.get('mitos'):
        partes += ['LOS MITOS DE ESTE EPISODIO']
        partes += [f'"{m}"' for m in c['mitos']]
    return partes


def _youtube(c: dict) -> dict:
    descripcion = '\n'.join([
        c['resumen'],
        '',
        'Detrás del Cartel. El lado B del mercado inmobiliario.',
        'Con Daniel Bryn y Víctor Miascovsky.',
        '',
        'Escuchalo también en Spotify y en Apple Podcasts: https://detrasdelcartel.com',
        '',
        'EN ESTE EPISODIO',
        # 🔴 Los minutos acá SÍ: en YouTube es lo que crea los hipervínculos de la barra,
        # y de acá puede sacar Google los «momentos clave» del resultado de búsqueda.
        *[f'{x["tiempo"]} {x["titulo"]}' for x in c['capitulos']],
        *_consultas_y_mitos(c),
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
            'Detrás del Cartel. El lado B del mercado inmobiliario.\n'
            'Con Daniel Bryn y Víctor Miascovsky.',
            # 🔴 LOS MINUTOS TAMBIÉN VAN. Estaba al revés: decía que en Spotify no servían.
            # Lo desmiente la propia pantalla de Spotify al publicar: «también puedes agregar
            # tus propios capítulos directamente a la descripción del episodio» (10-12-2026,
            # mirándola con Vic). Quedan clicables igual que en YouTube.
            'EN ESTE EPISODIO\n' + '\n'.join(
                f'{x["tiempo"]} {x["titulo"]}' for x in c['capitulos']),
            # Las consultas y los mitos: es el texto por el que te encuentran, y en Apple el
            # título y este cuerpo son lo único que hay.
            # Cada una es su propio párrafo: un bloque único de 2.000 caracteres no se lee.
            *[x for x in _consultas_y_mitos(c) if x.strip()],
            'Mirá el episodio en video y escuchalo en todas las plataformas: '
            '<a href="https://detrasdelcartel.com">detrasdelcartel.com</a>',
        ]), 'nota': 'HTML básico (p, br, listas, enlaces https). 🔴 SIN los minutos de los '
                    'capítulos: acá no crean hipervínculos y sólo ensucian'},
        # 🔴 SPOTIFY USA DOS IMÁGENES, no una. Lo descubrimos subiendo el CAP 01 el
        # 10-12-2026: al cambiar el audio por el video apareció una sección nueva.
        'imagen': {'valor': c['imagenes']['cuadrada'],
                   'nota': 'PORTADA cuadrada del episodio. Es la que viaja por el RSS: la que '
                           'ven Apple, Pocket Casts y el resto. Si falta, hereda la del programa'},
        'miniatura_del_video': {
            'valor': c['imagenes']['rectangular'],
            'nota': 'La tapa del VIDEO dentro de Spotify, 16:9. Sólo aparece si el episodio se '
                    'sube como video. Es la misma que la de YouTube, a propósito: el que te ve '
                    'en un lado y te busca en el otro tiene que reconocerte'},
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
        'estado': 'El botón sube el video, la miniatura y los subtítulos, y lo mete en la '
                  'lista del programa marcada como podcast. Siempre queda PRIVADO.',
        'pasos': [
            'Una sola vez: autorizar la cuenta del podcast con `python3 tools/youtube-auth.py`. '
            'El login de Google no lo puede hacer un programa.',
            'Botón «Subir a YouTube (privado)». Sube todo y deja el enlace acá.',
            'Mirarlo privado: que la miniatura se vea, que los capítulos salten bien.',
            'Recién ahí, ponerle la fecha de estreno.',
        ],
        'armar': _youtube,
    },
    {
        'id': 'spotify',
        'nombre': 'Spotify',
        'imagen': 'cuadrada',
        'publica': 'a_mano',
        'estado': 'No existe API pública para publicar: se sube a mano. Acá abajo está todo '
                  'listo para copiar y pegar. 🔴 Subir el VIDEO, no el audio: Spotify lo '
                  'muestra como video y manda la versión de audio por el RSS a todas las '
                  'demás plataformas.',
        'pasos': [
            'Entrar a creators.spotify.com con «Continuar con Google» (la cuenta del podcast; '
            'no tiene contraseña propia de Spotify). 🔴 Apagar la traducción de Chrome: rompe '
            'el botón Siguiente y muestra «Algo salió mal».',
            '🔴 Nuevo episodio → subir el MP4, no el MP3. La documentación de Spotify dice '
            'que el video se entrega como video EN Spotify y como audio por RSS en todas las '
            'demás plataformas: subiendo el video se tienen las dos cosas.',
            'Pegar el título y la descripción de acá arriba (CON los minutos: Spotify avisa '
            '«Timestamps detected» y los usa como capítulos).',
            'DOS imágenes: la portada CUADRADA del episodio (PORTADA_CAPNN.jpg) y, abajo, la '
            'MINIATURA 16:9 del video (MINIATURA_CAPNN.jpg, la misma de YouTube). Temporada 1 '
            'y el número de episodio, enteros sin cero adelante.',
            'Publicar, o programar la fecha con su propio calendario.',
            '🔴 Con el PRIMER episodio el programa se hace público y nace el feed RSS: '
            'Configuración → Disponibilidad → Distribución RSS. Ese enlace es el que necesita '
            'Apple. Tarda hasta un día en aparecer en el buscador de Spotify.',
        ],
        'enlaces': {
            'Panel de Spotify for Creators': 'https://creators.spotify.com/home',
            'Distribución y feed RSS': 'https://creators.spotify.com/pod/show/'
                                       '1ksoLOg5L9V1VlKSNnZz2b/podcast/distribution',
            'El programa, cuando sea público': 'https://open.spotify.com/show/'
                                               '1ksoLOg5L9V1VlKSNnZz2b',
        },
        'armar': _spotify,
    },
    {
        'id': 'apple',
        'nombre': 'Apple Podcasts',
        'imagen': 'cuadrada',
        'publica': 'hereda',
        'estado': 'No se carga nada: lee el feed RSS de Spotify. Lo único que se hace, una '
                  'vez en la vida, es dar de alta el programa.',
        'pasos': [
            'UNA SOLA VEZ, con el primer episodio ya publicado en Spotify: Apple Podcasts '
            'Connect → Añadir programa → «con un feed RSS» → pegar el feed de Spotify.',
            'Apple valida el feed (necesita al menos un episodio publicado) y lo revisa. '
            'Tarda unos días.',
            'De ahí en más, cada episodio nuevo aparece solo en unas horas. No se carga nada.',
            '🔴 Listar por RSS es GRATIS. El Apple Podcasters Program (US$ 19,99 al año) es '
            'para vender suscripciones: no hace falta. Si pidió datos de pago fue para '
            'activar la cuenta, no se cobra.',
            '⚠️ Del 24-12 al 1-1 hay demoras para programas y canales NUEVOS: conviene no '
            'dejar el alta para esos días.',
        ],
        'enlaces': {
            'Apple Podcasts Connect': 'https://podcastsconnect.apple.com',
            'Requisitos del feed': 'https://podcasters.apple.com/support/823-podcast-requirements',
            'Cómo funciona su buscador': 'https://podcasters.apple.com/support/3686-search-on-apple-podcasts',
        },
        'armar': _apple,
    },
]


def armar_todas(comun: dict) -> dict:
    """Lo común del episodio traducido a lo que lleva cada plataforma."""
    salida = {}
    for p in PLATAFORMAS:
        campos = p['armar'](comun)
        # 🔴 El filtro de los signos de IA se aplica ACÁ, sobre todo lo que sale publicado,
        # y no en cada texto a mano: así no depende de que nadie se olvide.
        for campo in campos.values():
            if isinstance(campo.get('valor'), str):
                campo['valor'] = sin_signos_de_ia(campo['valor'])
            elif isinstance(campo.get('valor'), list):
                campo['valor'] = [sin_signos_de_ia(v) if isinstance(v, str) else v
                                  for v in campo['valor']]
        salida[p['id']] = {
            'nombre': p['nombre'],
            'publica': p['publica'],
            'estado': p['estado'],
            'imagen_que_usa': p['imagen'],
            'pasos': p.get('pasos', []),
            'enlaces': p.get('enlaces', {}),
            'campos': campos,
        }
    return salida
