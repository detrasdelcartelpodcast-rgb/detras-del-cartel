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
        bloques.append({'planificado': inicio, 'fin_planificado': fin,
                        'titulo': titulo or 'Bloque',
                        'ancla': frases[0] if frases else ''})
    if not bloques:
        raise SystemExit('❌ La escaleta no tiene filas con tiempos')
    return tema, bloques, nombre


def anclar(bloques, tramos):
    """Busca en la transcripción la frase de la escaleta. Si no aparece, regla de tres."""
    duracion_real = tramos[-1]['seg']
    # 🔴 El plan es hasta donde TERMINA el último bloque, no hasta donde empieza. Con el
    # arranque del último, el factor salía inflado y el último capítulo caía en el final
    # exacto del video (comprobado el 10-12: 18:30 → 22:38, que es toda la duración).
    duracion_plan = max(b['fin_planificado'] for b in bloques) or duracion_real
    factor = duracion_real / duracion_plan if duracion_plan else 1

    VACIAS = {'de', 'la', 'el', 'que', 'en', 'y', 'a', 'un', 'una', 'se', 'no', 'es', 'lo', 'por'}

    # 🔴 Se recorre en el ORDEN DE LA ESCALETA y cada bloque se busca DESPUÉS del anterior.
    # Sin esto, un bloque puede engancharse con una frase parecida dicha antes y los capítulos
    # salen desordenados (pasó el 10-12 en el CAP 03: «Mito 1» cayó en 14:36 y «Buzón: Caso 2»
    # en 14:39, al revés de como va el programa). YouTube además exige orden creciente.
    anclados = []
    piso = 0
    for i, b in enumerate(bloques):
        estimado = int(b['planificado'] * factor)
        seg = max(estimado, piso + (0 if i == 0 else 30))
        como = 'regla de tres'
        if b['ancla']:
            palabras = set(normalizar(b['ancla']).split()) - VACIAS
            mejor, puntaje = None, 0
            for t in tramos:
                if t['seg'] < piso + (0 if i == 0 else 30):
                    continue
                if t['seg'] > estimado + 300:
                    break
                comunes = len(palabras & set(t['clave'].split()))
                if comunes > puntaje:
                    mejor, puntaje = t, comunes
            if mejor and puntaje >= max(3, len(palabras) // 3):
                seg, como = mejor['seg'], f'frase de la escaleta ({puntaje} palabras)'
        anclados.append({**b, 'seg': seg, 'como': como})
        piso = seg

    anclados[0]['seg'] = 0      # YouTube exige que el primer capítulo empiece en 0:00
    return anclados


def hhmmss(s: int) -> str:
    h, m, g = s // 3600, (s % 3600) // 60, s % 60
    return f'{h}:{m:02d}:{g:02d}' if h else f'{m}:{g:02d}'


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
        for c in capitulos:
            c['titulo'] = ajustes.get('capitulos', {}).get(c['titulo'], c['titulo'])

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
