#!/usr/bin/env python3
"""
Controles del reparto por plataforma. Correr con:  npm run probar

Lo que se comprueba es lo que distingue a una plataforma de otra, que es justamente lo que
se mezcla si alguien «unifica» los textos sin querer.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from plataformas import armar_todas, sin_marca, sin_numero   # noqa: E402

ok = 0


def prueba(nombre, fn):
    global ok
    fn()
    ok += 1
    print('✓', nombre)


COMUN = {
    'episodio': '01',
    'titulo': '#1 · La Decisión del Precio y Por Qué el 96% No Vende | Detrás del Cartel',
    'resumen': 'Dos o tres líneas.',
    'capitulos': [{'tiempo': '0:00', 'titulo': 'EL ARRANQUE'},
                  {'tiempo': '14:34', 'titulo': 'Buzón: Caso 2'}],
    'etiquetas': ['podcast inmobiliario', 'CABA'],
    'duracion': '22:38',
    'imagenes': {'rectangular': 'MINIATURA_CAP01.jpg', 'cuadrada': 'PORTADA_CAP01.jpg'},
    'estreno': None,
}
TODAS = armar_todas(COMUN)
HORA = re.compile(r'\b\d{1,2}:\d{2}\b')


def t_youtube_lleva_los_minutos():
    desc = TODAS['youtube']['campos']['descripcion']['valor']
    assert '0:00 EL ARRANQUE' in desc, 'en YouTube los minutos crean los hipervínculos'
    assert '14:34 Buzón: Caso 2' in desc


def t_spotify_no_lleva_los_minutos():
    desc = TODAS['spotify']['campos']['descripcion']['valor']
    assert not HORA.search(desc), f'se colaron minutos en la descripción de Spotify: {desc}'


def t_spotify_sin_la_marca_en_el_titulo():
    t = TODAS['spotify']['campos']['titulo']['valor']
    assert t.endswith('No Vende')
    assert '|' not in t, 'el nombre del programa no va: ya es la carpeta'
    assert not t.startswith('#'), 'el número va en su campo, no en el título'
    # Y que no se rompan si el título no los trae.
    assert sin_marca('Un título cualquiera') == 'Un título cualquiera'
    assert sin_numero('Un título cualquiera') == 'Un título cualquiera'


def t_youtube_si_lleva_la_marca():
    assert TODAS['youtube']['campos']['titulo']['valor'].endswith('| Detrás del Cartel'), \
        'en YouTube el video aparece suelto: el nombre del programa tiene que ir'


def t_cada_una_usa_su_imagen():
    assert TODAS['youtube']['imagen_que_usa'] == 'rectangular'
    assert TODAS['spotify']['imagen_que_usa'] == 'cuadrada'
    assert TODAS['apple']['imagen_que_usa'] == 'cuadrada'
    assert 'MINIATURA' in TODAS['youtube']['campos']['imagen']['valor']
    assert 'PORTADA' in TODAS['spotify']['campos']['imagen']['valor']


def t_limites_de_youtube():
    c = TODAS['youtube']['campos']
    assert len(c['titulo']['valor']) <= c['titulo']['limite'], 'el título pasa los 100 caracteres'
    assert len(c['descripcion']['valor']) <= c['descripcion']['limite']
    assert len(' '.join(c['etiquetas']['valor'])) <= c['etiquetas']['limite']


def t_apple_no_carga_nada():
    assert TODAS['apple']['publica'] == 'hereda'
    assert 'RSS' in TODAS['apple']['campos']['nada_que_cargar']['valor']


def t_html_de_spotify_bien_formado():
    desc = TODAS['spotify']['campos']['descripcion']['valor']
    assert desc.count('<p>') == desc.count('</p>'), 'HTML desbalanceado: el RSS lo copia tal cual'
    assert '<script' not in desc.lower()


prueba('YouTube: la descripción lleva los minutos de los capítulos', t_youtube_lleva_los_minutos)
prueba('🔴 Spotify: la descripción NO lleva minutos (ahí no son hipervínculos)', t_spotify_no_lleva_los_minutos)
prueba('Spotify: el título va sin «| Detrás del Cartel» (el programa ya es la carpeta)', t_spotify_sin_la_marca_en_el_titulo)
prueba('YouTube: el título SÍ lleva el nombre del programa (el video aparece suelto)', t_youtube_si_lleva_la_marca)
prueba('Cada plataforma usa su formato de imagen: YouTube rectangular, Spotify y Apple cuadrada', t_cada_una_usa_su_imagen)
prueba('YouTube: título, descripción y etiquetas dentro de sus límites', t_limites_de_youtube)
prueba('Apple: no se carga nada, lee el RSS de Spotify', t_apple_no_carga_nada)
prueba('Spotify: el HTML de las notas queda balanceado y sin scripts', t_html_de_spotify_bien_formado)

print(f'\n{ok} pruebas OK (plataformas)')
