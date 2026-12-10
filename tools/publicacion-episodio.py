#!/usr/bin/env python3
"""
Borrador de publicación de un episodio: título, descripción, CAPÍTULOS y etiquetas.

🔴 De dónde sale cada cosa (nada se inventa):
  · Los **bloques y sus nombres** salen de la ESCALETA (`Grabacion/Escaleta final 16-10.xlsx`,
    hoja «Escaleta Cap NN v2»). Es el guion real del rodaje.
  · Los **minutos** NO salen de la escaleta: salen de la TRANSCRIPCIÓN. La escaleta es lo
    planificado y siempre se corre (el CAP 01 estaba pensado en 20:30 y duró 22:38).
    Cada bloque se ancla buscando en la transcripción la frase que la escaleta tiene entre
    comillas angulares; si no aparece, se cae a una regla de tres sobre la duración real.
  · El **tema** del episodio sale del «Tema Eje» de la escaleta.

Es un BORRADOR para corregir: los nombres de los bloques son de producción («BLOQUE 3: Buzón»)
y hay que redactarlos para el oyente. Nada se publica sin el OK de Vic.

Uso:
  python3 tools/publicacion-episodio.py --episodio "DETRAS DEL CARTEL - CAP 01"
"""

from __future__ import annotations

import argparse
import json
import re
import unicodedata
from pathlib import Path

import openpyxl

import sys
sys.path.insert(0, str(Path(__file__).parent))
from plataformas import armar_todas            # noqa: E402  (hace falta el sys.path de arriba)

BASE = Path('/Users/victormiascovsky/Library/Mobile Documents/com~apple~CloudDocs/'
            'Personales/Detras del cartel')
MATERIAL = BASE / 'Episodios' / '_material'
ESCALETA = BASE / 'Grabacion' / 'Escaleta final 16-10.xlsx'

ETIQUETAS_FIJAS = ['podcast inmobiliario', 'mercado inmobiliario', 'Buenos Aires',
                   'CABA', 'zona norte', 'Detrás del Cartel', 'Daniel Bryn',
                   'Víctor Miascovsky']


def normalizar(t: str) -> str:
    t = unicodedata.normalize('NFKD', t.lower())
    t = ''.join(c for c in t if not unicodedata.combining(c))
    return re.sub(r'[^a-z0-9 ]+', ' ', t)


def leer_transcripcion(carpeta: Path):
    texto = (carpeta / 'transcripcion.txt').read_text(encoding='utf8')
    tramos = []
    for m in re.finditer(r'\[(\d{1,2}):(\d{2})(?::(\d{2}))?\]\s*(.+)', texto):
        seg = (int(m[1]) * 3600 + int(m[2]) * 60 + int(m[3])) if m[3] else int(m[1]) * 60 + int(m[2])
        tramos.append({'seg': seg, 'texto': m[4].strip(), 'clave': normalizar(m[4])})
    if not tramos:
        raise SystemExit('❌ La transcripción no tiene marcas de tiempo')
    return tramos


def leer_escaleta(numero: str):
    wb = openpyxl.load_workbook(ESCALETA, data_only=True)
    nombre = next((h for h in wb.sheetnames if re.search(rf'Cap\s*0*{int(numero)}\b', h)), None)
    if not nombre:
        raise SystemExit(f'❌ No hay hoja de escaleta para el capítulo {numero}')
    ws = wb[nombre]
    filas = [[('' if c is None else str(c)) for c in f] for f in ws.iter_rows(values_only=True)]

    tema = ''
    for f in filas[:3]:
        for c in f:
            if c.lower().startswith('tema eje'):
                tema = c.split(':', 1)[1].strip() if ':' in c else c
                # La celda trae pegados los datos de rodaje: «… | Duración: 20 Minutos |
                # Formato: 100% Paritario | Hoja de Mesa Apaisada». Eso no va en el título.
                tema = re.split(r'\s*\|\s*|\s+Duración:|\s+Formato:', tema)[0].strip()
    bloques = []
    for f in filas:
        paso = f[0] if f else ''
        m = re.match(r'(\d{1,2}):(\d{2})\s*-\s*(\d{1,2}):(\d{2})', paso)
        if not m:
            continue
        inicio = int(m[1]) * 60 + int(m[2])
        fin = int(m[3]) * 60 + int(m[4])

        # La celda viene así, en varias líneas:
        #   «00:32 - 02:30 / (2 min) / BLOQUE 0: / Presentación de Daniel / (Jingle)»
        # El nombre del bloque son las líneas de texto, sin la del tiempo, sin las de
        # duración y sin las acotaciones entre paréntesis. «BLOQUE 0:» se pega con la
        # línea siguiente, que es donde está el nombre de verdad.
        lineas = [l.strip() for l in paso.split('\n') if l.strip()]
        utiles = [l for l in lineas[1:]
                  if not l.startswith('(') and not re.match(r'^\d+\s*(min|seg)', l, re.I)]
        titulo = ' '.join(utiles)
        titulo = re.sub(r'\bBLOQUE\s*\d+\s*:?\s*', '', titulo, flags=re.I).strip(' :·-')
        titulo = re.sub(r'\s{2,}', ' ', titulo)

        disparador = f[2] if len(f) > 2 else ''
        frases = re.findall(r'«([^»]{15,})»', disparador)

        # 🔴 SUBCAPÍTULOS. Un bloque de la escaleta puede traer DOS cosas distintas dentro:
        # «BLOQUE 4: Mitos Express» del CAP 01 tiene el mito de Vic y el de Dani, y como
        # capítulo único el oyente no sabe que hay dos (Vic, 10-12-2026: *"creo que hay más
        # de un mito, deberías poner un poco más completo, salvo que no tengas la seguridad
        # de que te vaya a llevar exactamente"*).
        # Ese «salvo» es la regla: un subcapítulo SÓLO existe si su frase aparece de verdad
        # en la transcripción. Si no aparece, no se inventa un minuto: queda el bloque solo.
        subbloques = []
        for m2 in re.finditer(r'(MITO|CASO|PREGUNTA)\s*(\d)\s*(?:\([^)]*\))?\s*:?\s*«([^»]{15,})»',
                              disparador, re.I):
            etiqueta, orden, frase = m2[1].capitalize(), int(m2[2]), m2[3]
            if orden > 1:          # el primero YA es el arranque del bloque
                subbloques.append({'titulo': f'{etiqueta} {orden}', 'ancla': frase})

        # 🔴 EL TEXTO PARA LAS BÚSQUEDAS (Vic, 10-12-2026). El nombre del capítulo se muestra
        # en una tira angosta y se corta: tiene que ser corto. Pero la descripción tiene
        # 5.000 caracteres y es donde YouTube busca coincidencias, así que ahí van la
        # consulta COMPLETA y los mitos, con las palabras que la gente realmente escribe
        # («autorización exclusiva», «donación con usufructo», «quincho sin planos»).
        # Todo sale textual de la escaleta: es lo que se leyó al aire.
        consulta, mitos, apuntes = None, [], []
        if re.search(r'PREGUNTA\s+COMPLETA', disparador, re.I) and frases:
            consulta = frases[0]
        for m2 in re.finditer(r'MITO\s*\d\s*(?:\([^)]*\))?\s*:?\s*«([^»]{15,})»', disparador, re.I):
            mitos.append(m2[1])
        for linea in disparador.split('\n'):
            linea = linea.strip()
            if linea.startswith('•') and '«' not in linea:
                apuntes.append(linea.lstrip('•').strip())

        bloques.append({'planificado': inicio, 'fin_planificado': fin,
                        'titulo': titulo or 'Bloque',
                        'ancla': frases[0] if frases else '',
                        'subbloques': subbloques,
                        'consulta': consulta, 'mitos': mitos, 'apuntes': apuntes})
    if not bloques:
        raise SystemExit('❌ La escaleta no tiene filas con tiempos')
    return tema, bloques, nombre


def anclar(bloques, tramos):
    """
    A qué minuto del video corresponde cada punto de la escaleta.

    🔴 EL ORDEN DE LA ESCALETA NO MANDA. Comprobado el 10-12-2026 en el CAP 03: la escaleta
    pone la consulta de los 45 días antes que la de los 35 metros, y en la grabación salió
    al revés (7:08 y 12:08). Forzar el orden del guion colocaba capítulos donde no pasa nada
    y, peor, ponía el mito de la reserva en un minuto inventado cuando está dicho clarito en
    14:36. Así que: cada frase se busca en TODO el video, y el orden lo decide la grabación.
    Lo que no se encuentra —los bloques que en la escaleta no tienen frase textual, como la
    presentación o el cierre— va por regla de tres y queda MARCADO como aproximado.
    """
    duracion_real = tramos[-1]['seg']
    # 🔴 El plan es hasta donde TERMINA el último bloque, no hasta donde empieza. Con el
    # arranque del último, el factor salía inflado y el último capítulo caía en el final
    # exacto del video (comprobado el 10-12: 18:30 → 22:38, que es toda la duración).
    duracion_plan = max(b['fin_planificado'] for b in bloques) or duracion_real
    factor = duracion_real / duracion_plan if duracion_plan else 1

    VACIAS = {'de', 'la', 'el', 'que', 'en', 'y', 'a', 'un', 'una', 'se', 'no', 'es', 'lo', 'por'}

    def buscar(frase, preferido):
        """
        Dónde empieza en la transcripción lo que la escaleta tiene entre comillas.

        🔴 Se compara contra una VENTANA de líneas, no contra una sola. Las preguntas del
        buzón se leen casi palabra por palabra, pero ocupan 40 palabras repartidas en seis
        o siete líneas de la transcripción; buscándolas línea por línea nunca juntaban
        suficientes coincidencias y caían en «regla de tres» aunque estuvieran dichas tal
        cual. La ventana arranca en cada línea candidata y se extiende hasta cubrir el doble
        y medio de las palabras de la frase; el capítulo se ancla en la PRIMERA línea.

        Entre dos lugares que empatan gana el más cercano a donde la escaleta lo planificó:
        una palabra suelta se repite muchas veces a lo largo de una charla.
        """
        palabras = set(normalizar(frase).split()) - VACIAS
        if not palabras:
            return None, 0
        # Umbral: casi la mitad de las palabras con contenido. Se habla distinto de como se
        # escribe —se saltean palabras, se cambia el orden—, pero si no aparece ni la mitad
        # es que eso no se dijo ahí.
        objetivo = max(4, round(len(palabras) * 0.45))
        tope_ventana = len(palabras) * 2.5

        mejor, puntaje = None, 0
        for i, t in enumerate(tramos):
            vistas, contadas = set(), 0
            for u in tramos[i:]:
                dichas = u['clave'].split()
                vistas.update(dichas)
                contadas += len(dichas)
                if contadas > tope_ventana:
                    break
            comunes = len(palabras & vistas)
            if comunes > puntaje or (comunes == puntaje and mejor is not None
                                     and abs(t['seg'] - preferido) < abs(mejor['seg'] - preferido)):
                mejor, puntaje = t, comunes
        return (mejor, puntaje) if mejor and puntaje >= objetivo else (None, puntaje)

    # 1 · Todo lo que hay que ubicar: los bloques y, adentro, sus subcapítulos.
    puntos = []
    for b in bloques:
        puntos.append({**b, 'estimado': int(b['planificado'] * factor)})
        for sub in b.get('subbloques', []):
            puntos.append({**sub, 'planificado': b['planificado'],
                           'fin_planificado': b['fin_planificado'],
                           'estimado': int(b['planificado'] * factor), 'es_sub': True})

    # 2 · Cada frase, buscada en todo el video.
    #     🔴 Un BLOQUE que no se encuentra igual va, por regla de tres y marcado: existe,
    #     sólo que la escaleta no trae una frase textual suya (la presentación, el cierre).
    #     Un SUBCAPÍTULO que no se encuentra se DESCARTA: lo único que lo justificaba era
    #     estar dicho en el audio. Antes que un minuto inventado, no hay capítulo.
    ubicados = []
    for p in puntos:
        p['seg'], p['como'] = p['estimado'], 'regla de tres'
        if p.get('ancla'):
            mejor, puntaje = buscar(p['ancla'], p['estimado'])
            if mejor:
                p['seg'] = mejor['seg']
                p['como'] = f'frase de la escaleta ({puntaje} palabras)'
            elif p.get('es_sub'):
                print(f'   · «{p["titulo"]}» no se encontró en el audio: no se agrega')
                continue
        elif p.get('es_sub'):
            continue
        ubicados.append(p)
    puntos = ubicados

    # 3 · El orden lo decide la grabación. Primero el arranque, siempre en 0:00.
    puntos.sort(key=lambda p: (p['seg'], 0 if p['como'].startswith('frase') else 1))
    puntos[0]['seg'] = 0

    # 4 · YouTube exige orden creciente y capítulos de 10 segundos o más. Si dos quedaron
    #     encimados, el que se corre es el APROXIMADO: el anclado tiene prueba en el audio.
    MINIMO = 15
    salida = []
    for p in puntos:
        if salida and p['seg'] < salida[-1]['seg'] + MINIMO:
            if p['como'].startswith('frase') and not salida[-1]['como'].startswith('frase'):
                salida[-1]['seg'] = max(0, p['seg'] - MINIMO)       # corre el aproximado
                if len(salida) > 1 and salida[-1]['seg'] < salida[-2]['seg'] + MINIMO:
                    salida.pop()                                     # no entra: se descarta
                    print(f'   · se descarta un capítulo aproximado que no entraba')
            else:
                p['seg'] = salida[-1]['seg'] + MINIMO
                p['como'] += ' · corrido para no encimarse'
        if p['seg'] >= duracion_real:
            print(f'   · «{p["titulo"]}» caía después del final: se descarta')
            continue
        salida.append(p)
    return salida


def hhmmss(s: int) -> str:
    """
    Los minutos SIEMPRE con dos dígitos. Vic (10-12-2026), mirando la descripción ya subida:
    mezclar «0:00» con «14:27» deja la lista despareja; con «00:00» y «14:27» los capítulos
    quedan alineados en columna y se leen de un vistazo.
    YouTube acepta las dos formas: lo único que exige es que el primero sea cero.
    """
    h, m, g = s // 3600, (s % 3600) // 60, s % 60
    return f'{h}:{m:02d}:{g:02d}' if h else f'{m:02d}:{g:02d}'


def main():
    p = argparse.ArgumentParser(description='Borrador de publicación de un episodio')
    p.add_argument('--episodio', required=True, help='p. ej. «DETRAS DEL CARTEL - CAP 01»')
    args = p.parse_args()

    carpeta = MATERIAL / args.episodio
    if not (carpeta / 'transcripcion.txt').exists():
        raise SystemExit(f'❌ Falta la transcripción en {carpeta}')
    m = re.search(r'CAP\s*0*(\d+)', args.episodio, re.I)
    numero = str(int(m[1])).zfill(2) if m else '00'

    tramos = leer_transcripcion(carpeta)
    tema, bloques, hoja = leer_escaleta(numero)
    capitulos = anclar(bloques, tramos)

    """
    🔴 AJUSTES A MANO (`ajustes.json` en la carpeta del capítulo).
    La escaleta es lo PLANIFICADO y a veces no es lo que terminó diciéndose. Caso real
    (Vic, 10-12-2026): la escaleta del CAP 01 dice 96 %, pero **en el audio se dice 95 %**,
    y la miniatura tiene que decir lo mismo que se escucha. Antes que editar la planilla de
    rodaje, lo que se escriba acá manda. Claves: `titulo`, `resumen`, y `capitulos` como
    {nombre de producción: nombre para el oyente}.
    """
    ajustes = {}
    archivo_ajustes = carpeta / 'ajustes.json'
    if archivo_ajustes.exists():
        ajustes = json.loads(archivo_ajustes.read_text(encoding='utf8'))
        # 🔴 MINUTOS A MANO. Los bloques que la escaleta no trae entre comillas (la
        # presentación, el caso eje, el cierre) se ubican por regla de tres y pueden errarle:
        # «Salir 15% arriba» caía en 02:45 y el bloque arranca en 03:19 (Vic, 10-12-2026).
        # Treinta y cuatro segundos alcanzan para que el que hace clic caiga en otra cosa.
        # Lo que se escriba acá manda sobre el cálculo, y queda guardado para siempre.
        minutos = ajustes.get('minutos', {})
        for c in capitulos:
            if c['titulo'] in minutos:
                m, s = minutos[c['titulo']].split(':')
                c['seg'] = int(m) * 60 + int(s)
                c['como'] = 'puesto a mano'
            c['titulo'] = ajustes.get('capitulos', {}).get(c['titulo'], c['titulo'])
        capitulos.sort(key=lambda c: c['seg'])

    # Lo COMÚN del episodio: lo que es verdad del capítulo, sin forma de ninguna plataforma.
    # Cada plataforma lo traduce a lo suyo en `plataformas.py`.
    comun = {
        'episodio': numero,
        'titulo': ajustes.get('titulo') or f'#{int(numero)} · {tema} | Detrás del Cartel',
        'tema': tema,
        'resumen': ajustes.get('resumen') or
                   ('(dos o tres líneas propias: es lo primero que se lee y lo que citan los '
                    'buscadores)'),
        # Las claves que empiezan con «_» son notas para leer, no ajustes.
        'ajustado_a_mano': sorted(k for k in ajustes if not k.startswith('_')),
        'capitulos': [{'tiempo': hhmmss(c['seg']), 'titulo': c['titulo'],
                       'planificado': hhmmss(c['planificado']), 'anclado_por': c['como']}
                      for c in capitulos],
        # Para el cuerpo de la descripción (ver §«el texto para las búsquedas»).
        'consultas': [{'pregunta': b['consulta'],
                       'apuntes': b['apuntes'],
                       'respuesta': ajustes.get('respuestas', {}).get(b['consulta'], '')}
                      for b in bloques if b.get('consulta')],
        'mitos': [m for b in bloques for m in b.get('mitos', [])],
        'etiquetas': ETIQUETAS_FIJAS,
        'duracion_real_seg': tramos[-1]['seg'],
        'duracion': hhmmss(tramos[-1]['seg']),
        'escaleta': hoja,
        'estreno': None,          # la fecha de estreno, cuando Vic la decida
        'imagenes': {
            'rectangular': f'MINIATURA_CAP{numero}.jpg',
            'cuadrada': f'PORTADA_CAP{numero}.jpg',
        },
    }

    datos = {
        **comun,
        'plataformas': armar_todas(comun),
        'revisado': False,
        'aviso': ('BORRADOR. Los nombres de los capítulos son los de producción y hay que '
                  'redactarlos para el oyente. Los minutos SÍ son los reales, sacados de la '
                  'transcripción. Nada se publica sin el OK de Vic.'),
    }
    salida = carpeta / 'publicacion.json'
    # 🔴 Lo de YouTube (id del video, enlace, fecha de estreno) NO se vuelve a calcular acá:
    # lo escribe `subir-episodio.py` cuando sube. Si este programa reescribe el archivo entero
    # se lo lleva puesto, y la pantalla vuelve a ofrecer «subir» un episodio que ya está
    # arriba: el próximo clic serían 2,4 GB duplicados (pasó el 10-12-2026).
    if salida.exists():
        try:
            previo = json.loads(salida.read_text(encoding='utf8'))
            if previo.get('youtube'):
                datos['youtube'] = previo['youtube']
        except Exception:
            pass
    salida.write_text(json.dumps(datos, ensure_ascii=False, indent=2), encoding='utf8')

    print(f'✅ {salida}')
    print(f'   escaleta: {hoja} · duración real {hhmmss(tramos[-1]["seg"])} '
          f'(planificada {hhmmss(max(b["fin_planificado"] for b in bloques))})')
    for c in datos['capitulos']:
        print(f'   {c["tiempo"]:>7}  {c["titulo"][:48]:<50} ({c["anclado_por"]})')
    print('   plataformas: ' + ' · '.join(
        f'{p["nombre"]} ({p["publica"]})' for p in datos['plataformas'].values()))


if __name__ == '__main__':
    main()
