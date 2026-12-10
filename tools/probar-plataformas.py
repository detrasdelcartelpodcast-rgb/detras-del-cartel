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
    'titulo': 'El 95% no se vende: la decisión del precio | Detrás del Cartel #1',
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


def t_spotify_tambien_lleva_los_minutos():
    """Corregido el 10-12-2026: la pantalla de Spotify dice que los capítulos se pueden
    poner en la descripción, y quedan clicables. Antes esta prueba exigía lo contrario."""
    desc = TODAS['spotify']['campos']['descripcion']['valor']
    assert 'EN ESTE EPISODIO' in desc
    assert '0:00 EL ARRANQUE' in desc, 'el índice con los minutos tiene que estar'


def t_spotify_sin_la_marca_en_el_titulo():
    t = TODAS['spotify']['campos']['titulo']['valor']
    assert t == 'El 95% no se vende: la decisión del precio', t
    assert '|' not in t, 'el nombre del programa no va: ya es la carpeta'
    assert not t.startswith('#'), 'el número va en su campo, no en el título'
    # Y que no se rompan si el título no los trae.
    assert sin_marca('Un título cualquiera') == 'Un título cualquiera'
    assert sin_numero('Un título cualquiera') == 'Un título cualquiera'


def t_youtube_si_lleva_la_marca():
    t = TODAS['youtube']['campos']['titulo']['valor']
    assert 'Detrás del Cartel' in t, \
        'en YouTube el video aparece suelto: el nombre del programa tiene que ir'
    # 🔴 El gancho va primero: en el celular YouTube corta cerca de los 40 caracteres.
    assert not t.startswith('#'), 'el número al principio se come el gancho'
    assert len(t) <= 100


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
prueba('Spotify: la descripción SÍ lleva el índice con los minutos', t_spotify_tambien_lleva_los_minutos)
prueba('Spotify: el título va sin «| Detrás del Cartel» (el programa ya es la carpeta)', t_spotify_sin_la_marca_en_el_titulo)
prueba('YouTube: el título SÍ lleva el nombre del programa (el video aparece suelto)', t_youtube_si_lleva_la_marca)
prueba('Cada plataforma usa su formato de imagen: YouTube rectangular, Spotify y Apple cuadrada', t_cada_una_usa_su_imagen)
prueba('YouTube: título, descripción y etiquetas dentro de sus límites', t_limites_de_youtube)
prueba('Apple: no se carga nada, lee el RSS de Spotify', t_apple_no_carga_nada)
prueba('Spotify: el HTML de las notas queda balanceado y sin scripts', t_html_de_spotify_bien_formado)

print(f'\n{ok} pruebas OK (plataformas)')


# ─────────────────────────────────────────── el orden de los capítulos
# 🔴 El error del 10-12-2026: la escaleta del CAP 03 pone la consulta de los 45 días antes
# que la de los 35 metros, y en la grabación salió al revés. Forzar el orden del guion ponía
# capítulos donde no pasa nada. Esta prueba usa una escaleta y una transcripción inventadas
# con el orden cambiado a propósito.

import importlib.util                                           # noqa: E402

_ruta = Path(__file__).parent / 'publicacion-episodio.py'
_spec = importlib.util.spec_from_file_location('publicacion_episodio', _ruta)
_pub = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_pub)


def _tramos(pares):
    return [{'seg': s, 'texto': t, 'clave': _pub.normalizar(t)} for s, t in pares]


def t_manda_la_grabacion_no_la_escaleta():
    bloques = [
        {'planificado': 0, 'fin_planificado': 30, 'titulo': 'Arranque',
         'ancla': 'Arrancamos con el dato del setenta por ciento que vende para comprar', 'subbloques': []},
        {'planificado': 60, 'fin_planificado': 120, 'titulo': 'Caso A',
         'ancla': 'el comprador me exige escriturar en cuarenta y cinco dias y no encuentro donde mudarme', 'subbloques': []},
        {'planificado': 120, 'fin_planificado': 180, 'titulo': 'Caso B',
         'ancla': 'mi casa tiene noventa metros cubiertos y construimos un quincho de treinta y cinco metros sin planos', 'subbloques': []},
    ]
    tramos = _tramos([
        (0, 'Arrancamos con el dato del setenta por ciento que vende para comprar otra'),
        (40, 'Mi casa tiene noventa metros cubiertos segun el titulo'),
        (45, 'pero construimos un quincho de treinta y cinco metros mas sin planos municipales'),
        (100, 'El comprador me exige escriturar en cuarenta y cinco dias'),
        (105, 'y todavia no encuentro donde mudarme asi que estoy complicado'),
        (170, 'cierre del programa'),
    ])
    r = _pub.anclar(bloques, tramos)
    nombres = [x['titulo'] for x in r]
    assert nombres.index('Caso B') < nombres.index('Caso A'), \
        f'el orden lo decide la grabación, no la escaleta: salió {nombres}'
    assert [x['seg'] for x in r] == sorted(x['seg'] for x in r), 'YouTube exige orden creciente'
    assert r[0]['seg'] == 0, 'el primer capítulo tiene que empezar en 0:00'


def t_la_pregunta_larga_ancla_aunque_este_repartida():
    """Se lee en varias líneas de la transcripción: hay que buscarla por ventana."""
    bloques = [
        {'planificado': 0, 'fin_planificado': 60, 'titulo': 'Arranque', 'ancla': '', 'subbloques': []},
        {'planificado': 60, 'fin_planificado': 120, 'titulo': 'Buzón',
         'ancla': 'Firme una autorizacion exclusiva por cuatro meses y ya pasaron casi tres meses '
                  'con solo dos visitas y nunca me dieron una devolucion', 'subbloques': []},
    ]
    tramos = _tramos([
        (0, 'hola que tal arrancamos'),
        (80, 'Firme una autorizacion exclusiva por cuatro meses con una inmobiliaria'),
        (84, 'ya pasaron casi tres meses y tuvimos solo dos visitas'),
        (88, 'nunca me dieron una devolucion de que dijeron los interesados'),
        (150, 'seguimos'),
    ])
    r = _pub.anclar(bloques, tramos)
    buzon = next(x for x in r if x['titulo'] == 'Buzón')
    assert buzon['como'].startswith('frase'), f'tenía que anclarse por la frase: {buzon["como"]}'
    assert buzon['seg'] == 80, f'ancla en la PRIMERA línea de la pregunta, no en el medio: {buzon["seg"]}'


def t_lo_que_no_esta_no_se_inventa():
    bloques = [
        {'planificado': 0, 'fin_planificado': 60, 'titulo': 'Arranque', 'ancla': '', 'subbloques': []},
        {'planificado': 60, 'fin_planificado': 120, 'titulo': 'Mitos',
         'ancla': 'no tengo apuro espero al que se enamore de la casa',
         'subbloques': [{'titulo': 'Mito 2',
                         'ancla': 'le puse mucha plata en reformas y lo tengo que recuperar todo'}]},
    ]
    tramos = _tramos([
        (0, 'arrancamos'),
        (70, 'no tengo apuro economico yo espero al que se enamore de la casa'),
        (150, 'cerramos el programa'),
    ])
    r = _pub.anclar(bloques, tramos)
    assert not any(x['titulo'] == 'Mito 2' for x in r), \
        'el segundo mito no se dijo: no puede aparecer con un minuto inventado'


prueba('🔴 Capítulos: el orden lo decide la grabación, no la escaleta', t_manda_la_grabacion_no_la_escaleta)
prueba('Capítulos: una pregunta larga ancla aunque esté repartida en varias líneas', t_la_pregunta_larga_ancla_aunque_este_repartida)
prueba('🔴 Capítulos: un subcapítulo que no está en el audio NO se agrega', t_lo_que_no_esta_no_se_inventa)

print(f'{ok} pruebas OK (plataformas y capítulos)')


def t_sin_signos_de_ia():
    """Vic, 28-11-2026: ni comillas angulares ni raya larga en ningún texto publicado."""
    for id_p, p in TODAS.items():
        for k, campo in p['campos'].items():
            v = campo.get('valor')
            textos = v if isinstance(v, list) else [v]
            for x in textos:
                if not isinstance(x, str):
                    continue
                for s in ('«', '»', '—'):
                    assert s not in x, f'{id_p}.{k} tiene «{s}»: delata un texto de IA'


prueba('🔴 Nada publicado lleva comillas angulares ni raya larga', t_sin_signos_de_ia)


# ───────────────────────────────────── nada a medio escribir sale publicado
# El error del 10-12-2026: el CAP 01 subió a YouTube con «(dos o tres líneas propias…)» y con
# «[BORRADOR, sale de la escaleta y hay que redactarlo]» adentro de la descripción.

_rs = Path(__file__).parent / 'subir-episodio.py'
_ss = importlib.util.spec_from_file_location('subir_episodio', _rs)
_sub = importlib.util.module_from_spec(_ss)
_ss.loader.exec_module(_sub)


def _frena(campos):
    try:
        _sub.frenar_si_esta_a_medias(campos)
        return False
    except SystemExit:
        return True


def t_no_sube_con_marcas_de_borrador():
    assert _frena({'descripcion': {'valor': 'Bla\n→ [BORRADOR, sale de la escaleta] bla'}}), \
        'tiene que frenar una descripción con BORRADOR'
    assert _frena({'descripcion': {'valor': '(dos o tres líneas propias: es lo primero…)'}}), \
        'tiene que frenar el texto de relleno del resumen'
    assert _frena({'titulo': {'valor': 'Episodio PENDIENTE de título'}}), \
        'también mira el título'


def t_deja_pasar_un_texto_terminado():
    bueno = {'titulo': {'valor': '#1 · La decisión del precio | Detrás del Cartel'},
             'descripcion': {'valor': 'Solo se vende el 4% de las propiedades por mes en CABA.\n'
                                      '0:00 El dato\n"Firmé una autorización exclusiva."\n'
                                      '→ El plazo es normal; el problema es la falta de reportes.'}}
    assert not _frena(bueno), 'un texto terminado tiene que poder subir'


prueba('🔴 No se sube nada con marcas de borrador ni texto de relleno', t_no_sube_con_marcas_de_borrador)
prueba('Un texto terminado sí pasa el control', t_deja_pasar_un_texto_terminado)
print(f'{ok} pruebas OK (todo)')


# ─────────────────────────────────────────── los subtítulos van ARRIBA del cuadro
# Probado en el video real el 10-12-2026: abajo se montaban sobre los rótulos con los
# nombres de los conductores. YouTube guarda la posición del WebVTT y la respeta.

_rt = Path(__file__).parent / 'transcribir-episodio.py'
_st = importlib.util.spec_from_file_location('transcribir_episodio', _rt)
_tr = importlib.util.module_from_spec(_st)
_st.loader.exec_module(_tr)

SRT = """1
00:00:00,000 --> 00:00:02,000
Primera linea

2
00:00:02,439 --> 00:00:08,098
Segunda linea
partida en dos

3
00:00:09,000 --> 00:00:10,000

"""


def t_el_vtt_pide_los_carteles_arriba():
    v = _tr.a_vtt(SRT)
    assert v.startswith('WEBVTT'), 'tiene que ser un WebVTT válido'
    assert v.count('line:0%') == 2, f'los dos carteles con texto van arriba: {v}'
    assert '00:00:02.439 -->' in v, 'la coma del .srt pasa a punto en el .vtt'
    assert 'partida en dos' in v, 'no se pierden los renglones'


def t_el_vtt_saltea_los_carteles_vacios():
    v = _tr.a_vtt(SRT)
    assert '00:00:09.000' not in v, 'un cartel sin texto no va'


def t_los_nombres_propios_tambien_en_el_vtt():
    v = _tr.a_vtt('1\n00:00:00,000 --> 00:00:02,000\nDaniel Brin en Zipcoach\n')
    corregido = _tr.corregir(v)
    assert 'Daniel Bryn' in corregido and 'Zipcode' in corregido


prueba('🔴 Subtítulos: el .vtt pide los carteles ARRIBA (abajo tapan los nombres)', t_el_vtt_pide_los_carteles_arriba)
prueba('Subtítulos: los carteles vacíos no pasan al .vtt', t_el_vtt_saltea_los_carteles_vacios)
prueba('Subtítulos: las correcciones de nombres también valen en el .vtt', t_los_nombres_propios_tambien_en_el_vtt)
print(f'{ok} pruebas OK (todo)')
