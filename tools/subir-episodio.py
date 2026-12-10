#!/usr/bin/env python3
"""
Sube un episodio a YouTube. Todo por la API oficial, desde la app, sin abrir Studio.

Pedido de Vic (10-12-2026): *"resolvé el proceso de subida; yo no debería ir y buscar el
archivo y engancharlo, nada de Studio, todo interno, no me mandes a otro lado"*.

Y no, no es un robot de navegador: es la API de YouTube. Un robot que mueve el mouse se rompe
cada vez que Google cambia un botón; la API es un contrato que ellos sostienen.

Qué hace, en orden:
  1. Sube el video (en pedazos, así una subida de 2 GB se puede reanudar), con el título, la
     descripción con los capítulos, las etiquetas y el idioma.
  2. Le pone la miniatura.
  3. Le carga los subtítulos (.srt) en español.
  4. Lo mete en la lista de reproducción del programa y marca esa lista COMO PODCAST
     (`status.podcastStatus = enabled`), que es lo que lo hace aparecer en YouTube Music con
     descarga y reproducción en segundo plano. Eso también sale por API: no hay que ir a
     Studio. La lista necesita tener imagen para poder marcarse.

🔴 SIEMPRE SE SUBE EN PRIVADO. La fecha de estreno se pone después, cuando Vic lo mire y lo
apruebe (`--programar "2026-12-20 09:00"`). Nada se hace público solo.

Uso:
  python3 tools/subir-episodio.py --episodio "DETRAS DEL CARTEL - CAP 01"
  python3 tools/subir-episodio.py --episodio "…" --programar "2026-12-20 09:00"
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path

import requests

BASE = Path('/Users/victormiascovsky/Library/Mobile Documents/com~apple~CloudDocs/'
            'Personales/Detras del cartel')
EPISODIOS = BASE / 'Episodios'
MATERIAL = EPISODIOS / '_material'
MINIATURAS = BASE / 'Miniaturas'
TOKEN = Path(os.path.expanduser('~/.youtube-podcast-token.json'))

LISTA = 'Detrás del Cartel'
API = 'https://www.googleapis.com/youtube/v3'
SUBIDA = 'https://www.googleapis.com/upload/youtube/v3'
TROZO = 8 * 1024 * 1024          # 8 MB por pedazo
BUENOS_AIRES = timezone(timedelta(hours=-3))   # sin horario de verano desde 2009


# ------------------------------------------------------------------ permiso
def acceso() -> str:
    """El permiso vigente. Se renueva solo con el refresh_token; no se imprime nunca."""
    if not TOKEN.exists():
        raise SystemExit('❌ Falta autorizar la cuenta del podcast.\n'
                         '   Corré una sola vez:  python3 tools/youtube-auth.py')
    d = json.loads(TOKEN.read_text())
    r = requests.post('https://oauth2.googleapis.com/token', timeout=30, data={
        'client_id': d['client_id'], 'client_secret': d['client_secret'],
        'refresh_token': d['refresh_token'], 'grant_type': 'refresh_token'})
    t = r.json()
    if 'access_token' not in t:
        raise SystemExit(f'❌ El permiso no se pudo renovar ({t.get("error", "?")}). '
                         'Volvé a correr tools/youtube-auth.py')
    return t['access_token']


def motivo(r) -> str:
    try:
        e = r.json()['error']
        return f"{e.get('code')} {e.get('message', '')[:300]}"
    except Exception:
        return f'{r.status_code} {r.text[:200]}'


def anotar(carpeta: Path, nuevo: dict):
    """
    Guarda lo de YouTube en publicacion.json SIN pisar el resto.

    🔴 Se vuelve a LEER el archivo justo antes de escribir. El 10-12-2026 una subida de 2,4 GB
    leyó el JSON al arrancar, tardó veinte minutos, y al terminar lo escribió entero con esa
    copia vieja: se llevó puestos los textos que se habían terminado mientras tanto. Un
    archivo que tarda minutos en escribirse no se puede guardar con lo que se leyó al empezar.
    """
    archivo = carpeta / 'publicacion.json'
    datos = json.loads(archivo.read_text(encoding='utf8'))
    datos.setdefault('youtube', {}).update(nuevo)
    archivo.write_text(json.dumps(datos, ensure_ascii=False, indent=2), encoding='utf8')


def revisar(r, que: str):
    if r.status_code >= 400:
        raise SystemExit(f'❌ {que}: {motivo(r)}')
    return r.json() if r.text else {}


# 🔴 CONTROL BLOQUEANTE: NADA A MEDIO ESCRIBIR SALE DEL ESTUDIO.
# Vic, 10-12-2026, mirando el video ya subido: *"se dieron cosas entre paréntesis y cosas que
# dicen borrador que quizás no se deben haber publicado"*. Tenía razón: subió con el texto de
# relleno «(dos o tres líneas propias…)» y con los «[BORRADOR, sale de la escaleta…]» adentro
# de la descripción. Confiar en acordarse no es un control. Esto frena la subida.
# (Es la misma regla que ya rige en el resto del ecosistema: los rótulos entre paréntesis o
# corchetes no se imprimen, y ningún agente afloja un umbral.)
A_MEDIO_ESCRIBIR = ['[BORRADOR', 'BORRADOR,', '(dos o tres líneas', 'hay que redactarlo',
                    'completar', 'PENDIENTE', 'XXX', 'TODO:', 'lo decidís vos']


def frenar_si_esta_a_medias(campos: dict):
    sucios = []
    for nombre in ('titulo', 'descripcion'):
        texto = campos.get(nombre, {}).get('valor') or ''
        for marca in A_MEDIO_ESCRIBIR:
            if marca.lower() in texto.lower():
                sucios.append(f'{nombre}: «{marca}»')
    if sucios:
        raise SystemExit(
            '🛑 NO se sube: el texto está a medio escribir.\n   ' + '\n   '.join(sucios) +
            '\n\n   Esto sale publicado tal cual y lo lee cualquiera. Terminá el texto en\n'
            '   ajustes.json (claves «resumen» y «respuestas»), volvé a correr\n'
            '   publicacion-episodio.py y recién ahí subí.')


class PasoFallido(Exception):
    """
    🔴 Un paso secundario que falla NO puede tirar abajo la subida.
    Pasó el 10-12-2026: subieron 2,4 GB enteros, YouTube rechazó la miniatura porque el canal
    todavía no estaba verificado por teléfono, el programa cortó ahí y no llegó a guardar el id
    del video. La pantalla lo mostraba como «no subido» y el próximo clic habría subido un
    duplicado de 2,4 GB. Ahora cada paso se anota, se sigue, y al final se dice qué faltó.
    """


# ------------------------------------------------------------------- pasos
def subir_video(h, video: Path, cuerpo: dict) -> str:
    """Subida reanudable: se pide una sesión y se mandan pedazos."""
    r = requests.post(f'{SUBIDA}/videos', timeout=60,
                      params={'part': 'snippet,status', 'uploadType': 'resumable'},
                      headers={**h, 'Content-Type': 'application/json; charset=UTF-8',
                               'X-Upload-Content-Type': 'video/*',
                               'X-Upload-Content-Length': str(video.stat().st_size)},
                      data=json.dumps(cuerpo).encode())
    if r.status_code >= 400:
        revisar(r, 'abriendo la subida')
    sesion = r.headers['Location']

    total = video.stat().st_size
    enviado = 0
    with video.open('rb') as f:
        while enviado < total:
            pedazo = f.read(TROZO)
            fin = enviado + len(pedazo) - 1
            for intento in range(5):
                rr = requests.put(sesion, data=pedazo, timeout=300, headers={
                    'Content-Length': str(len(pedazo)),
                    'Content-Range': f'bytes {enviado}-{fin}/{total}'})
                if rr.status_code in (200, 201, 308):
                    break
                # 5xx: se reintenta con espera creciente, que es lo que pide la documentación.
                if rr.status_code < 500:
                    revisar(rr, 'subiendo el video')
                time.sleep(2 ** intento)
            else:
                raise SystemExit('❌ La subida falló cinco veces seguidas. Probá de nuevo.')
            enviado = fin + 1
            print(f'   {enviado * 100 // total}% ({enviado // 1048576} de {total // 1048576} MB)',
                  flush=True)
            if rr.status_code in (200, 201):
                return rr.json()['id']
    raise SystemExit('❌ Se mandó todo el archivo y YouTube no devolvió el id del video')


def poner_miniatura(h, video_id: str, imagen: Path):
    with imagen.open('rb') as f:
        r = requests.post(f'{SUBIDA}/thumbnails/set', timeout=120, params={'videoId': video_id},
                          headers={**h, 'Content-Type': 'image/jpeg'}, data=f.read())
    if r.status_code >= 400:
        extra = ''
        if 'thumbnail' in r.text.lower() and r.status_code == 403:
            extra = ('\n      🔴 YouTube pide el CANAL VERIFICADO POR TELÉFONO para poder usar '
                     'miniaturas propias.\n      Se hace una vez, con un SMS, en '
                     'https://www.youtube.com/verify\n      Después: --completar, que lo '
                     'reintenta sin volver a subir el video.')
        raise PasoFallido(f'la miniatura: {motivo(r)}{extra}')


def poner_subtitulos(h, video_id: str, srt: Path):
    """
    Carga el .srt. Si la pista YA existe, la REEMPLAZA en vez de agregar otra.

    Hizo falta el 10-12-2026: Whisper había escrito «Daniel Brin» y «Zipcoach», se corrigieron
    los subtítulos y había que volver a subirlos. Insertando de nuevo quedarían dos pistas en
    español y el espectador elegiría cualquiera de las dos.
    """
    existentes = requests.get(f'{API}/captions', headers=h, timeout=30,
                              params={'part': 'id,snippet', 'videoId': video_id})
    # 🔴 Sólo la pista NUESTRA. YouTube genera la suya automáticamente («trackKind: asr») y
    # esa no se puede modificar: devuelve 403 «permisos insuficientes», que despista porque
    # suena a un problema de autorización y no lo es (comprobado el 10-12-2026).
    pista = None
    if existentes.status_code < 400:
        for c in existentes.json().get('items', []):
            s = c['snippet']
            if s.get('language') == 'es' and s.get('trackKind') == 'standard':
                pista = c['id']
                break

    meta = {'snippet': {'videoId': video_id, 'language': 'es', 'name': 'Español',
                        'isDraft': False}}
    if pista:
        meta = {'id': pista, 'snippet': {'isDraft': False}}
    limite = '===limite==='
    cuerpo = (f'--{limite}\r\nContent-Type: application/json; charset=UTF-8\r\n\r\n'
              f'{json.dumps(meta)}\r\n--{limite}\r\nContent-Type: application/octet-stream\r\n\r\n'
              ).encode() + srt.read_bytes() + f'\r\n--{limite}--\r\n'.encode()
    enviar = requests.put if pista else requests.post
    r = enviar(f'{SUBIDA}/captions', timeout=120, params={'part': 'id,snippet' if pista else 'snippet'},
               headers={**h, 'Content-Type': f'multipart/related; boundary={limite}'},
               data=cuerpo)
    if r.status_code >= 400:
        raise PasoFallido(f'los subtítulos: {motivo(r)}')
    print('      (pista reemplazada)' if pista else '      (pista nueva)')


def lista_del_programa(h) -> str:
    """La lista del podcast: se busca por nombre y, si no está, se crea."""
    r = requests.get(f'{API}/playlists', timeout=30, headers=h,
                     params={'part': 'id,snippet', 'mine': 'true', 'maxResults': 50})
    for it in revisar(r, 'leyendo las listas').get('items', []):
        if it['snippet']['title'].strip().lower() == LISTA.lower():
            return it['id']
    r = requests.post(f'{API}/playlists', timeout=30,
                      headers={**h, 'Content-Type': 'application/json'},
                      params={'part': 'snippet,status'},
                      data=json.dumps({
                          'snippet': {'title': LISTA, 'defaultLanguage': 'es',
                                      'description': 'El lado B del mercado inmobiliario. '
                                                     'Con Daniel Bryn y Víctor Miascovsky.'},
                          'status': {'privacyStatus': 'public'}}).encode())
    return revisar(r, 'creando la lista')['id']


def marcar_como_podcast(h, lista_id: str):
    """
    Esto es lo que lo hace aparecer en YouTube Music, con descarga y reproducción en segundo
    plano sin Premium. Sale por API: `status.podcastStatus = enabled`.
    🔴 YouTube exige que la lista TENGA IMAGEN para poder marcarla. Si todavía no tiene
    (lista recién creada, sin videos), no se puede: no es un error nuestro y se avisa.
    """
    r = requests.get(f'{API}/playlists', timeout=30, headers=h,
                     params={'part': 'snippet,status', 'id': lista_id})
    actual = revisar(r, 'leyendo la lista')['items'][0]
    if actual.get('status', {}).get('podcastStatus') == 'enabled':
        print('   la lista ya estaba marcada como podcast')
        return
    cuerpo = {'id': lista_id, 'snippet': {'title': actual['snippet']['title'],
                                          'description': actual['snippet'].get('description', '')},
              'status': {**actual.get('status', {}), 'podcastStatus': 'enabled'}}
    r = requests.put(f'{API}/playlists', timeout=30, params={'part': 'snippet,status'},
                     headers={**h, 'Content-Type': 'application/json'},
                     data=json.dumps(cuerpo).encode())
    if r.status_code >= 400:
        print(f'   ⚠️  no se pudo marcar como podcast: {motivo(r)}')
        if 'recondition' in r.text:
            # 🔴 NO SABEMOS CUÁL ES LA CONDICIÓN, y conviene decirlo así en vez de inventar.
            # El 10-12-2026 se probó con la lista pública, con imagen propia (la documentación
            # dice que la imagen es el requisito) y con el episodio ya público y procesado.
            # Las tres condiciones cumplidas y YouTube sigue devolviendo «Precondition check
            # failed» sin decir cuál. Primero supuse que era la imagen: era una suposición y
            # estaba equivocada.
            print('      YouTube no dice cuál es la condición que falta, y probamos con la '
                  'lista pública,\n      con imagen y con el episodio ya público. Es el único '
                  'paso del circuito que hoy\n      no sale por API: se hace una vez desde '
                  'Studio → Contenido → Playlists →\n      «Detrás del Cartel» → Configurar '
                  'como podcast. Después no hay que volver a tocarlo.')
        return
    print('   lista marcada como podcast (entra en YouTube Music)')


def agregar_a_lista(h, lista_id: str, video_id: str):
    """
    🔴 Si ya está, no se agrega de nuevo. Cada `--completar` lo volvía a meter: el CAP 01
    terminó seis veces en la lista (comprobado el 10-12-2026 en el control final). YouTube
    permite repetir un video en una lista, así que no se queja: hay que preguntar antes.
    """
    ya = requests.get(f'{API}/playlistItems', headers=h, timeout=30,
                      params={'part': 'snippet', 'playlistId': lista_id, 'maxResults': 50})
    if ya.status_code < 400:
        for i in ya.json().get('items', []):
            if i['snippet']['resourceId'].get('videoId') == video_id:
                print('      (ya estaba en la lista)')
                return

    r = requests.post(f'{API}/playlistItems', timeout=30, params={'part': 'snippet'},
                      headers={**h, 'Content-Type': 'application/json'},
                      data=json.dumps({'snippet': {
                          'playlistId': lista_id,
                          'resourceId': {'kind': 'youtube#video', 'videoId': video_id}}}).encode())
    if r.status_code >= 400:
        raise PasoFallido(f'en la lista: {motivo(r)}')


# -------------------------------------------------------------------- main
def main():
    p = argparse.ArgumentParser(description='Sube un episodio a YouTube (siempre en privado)')
    p.add_argument('--episodio', required=True)
    p.add_argument('--programar', help='Fecha de estreno «AAAA-MM-DD HH:MM» (hora de Buenos Aires). '
                                       'Sin esto queda privado sin fecha.')
    p.add_argument('--visibilidad', choices=['private', 'unlisted', 'public'],
                   help='Cambia sólo la visibilidad del video ya subido. «public» lo hace '
                        'público YA; «private» lo vuelve a esconder. No toca nada más.')
    p.add_argument('--solo-textos', action='store_true',
                   help='El video ya está subido: sólo corrige título, descripción, capítulos '
                        'y etiquetas. No toca el archivo ni la miniatura.')
    p.add_argument('--completar', action='store_true',
                   help='El video YA está subido: sólo rehace lo que faltó (miniatura, '
                        'subtítulos, lista). No vuelve a subir el archivo.')
    args = p.parse_args()

    carpeta = MATERIAL / args.episodio
    datos = json.loads((carpeta / 'publicacion.json').read_text(encoding='utf8'))
    yt = datos['plataformas']['youtube']['campos']
    numero = datos['episodio']

    video = next((v for v in sorted(EPISODIOS.iterdir())
                  if v.suffix.lower() in ('.mp4', '.mov', '.m4v') and args.episodio in v.name), None)
    if not video:
        raise SystemExit(f'❌ No encuentro el video de {args.episodio} en {EPISODIOS}')
    miniatura = MINIATURAS / f'MINIATURA_CAP{numero}.jpg'
    # 🔴 Se sube el .vtt, no el .srt: el .vtt lleva la posición que pone los carteles ARRIBA,
    # fuera de donde la edición dibuja los nombres de los conductores. Comprobado en el video
    # real el 10-12-2026. Si por lo que sea no está, se cae al .srt y salen abajo.
    srt = carpeta / 'subtitulos.vtt'
    if not srt.exists():
        srt = carpeta / 'subtitulos.srt'

    frenar_si_esta_a_medias(yt)          # 🔴 antes de cualquier otra cosa

    estado = {'privacyStatus': 'private', 'selfDeclaredMadeForKids': False}
    if args.programar:
        # 🔴 La fecha se escribe en hora de Buenos Aires y YouTube la quiere en UTC.
        # Estaba MAL: `strptime` devuelve una fecha sin huso, y el código le pegaba el huso
        # UTC encima en vez de convertirla. Pedir las 09:00 publicaba a las 06:00 de Buenos
        # Aires, tres horas antes. Lo encontró una revisión externa el 10-12-2026, antes de
        # programar el CAP 02.
        # Buenos Aires es UTC-3 todo el año: no hay horario de verano desde 2009.
        local = datetime.strptime(args.programar, '%Y-%m-%d %H:%M').replace(tzinfo=BUENOS_AIRES)
        estado['publishAt'] = local.astimezone(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')

    cuerpo = {
        'snippet': {
            'title': yt['titulo']['valor'][:100],
            'description': yt['descripcion']['valor'][:5000],
            'tags': yt['etiquetas']['valor'],
            'categoryId': '22',                 # Gente y blogs: es la de los programas de charla
            'defaultLanguage': 'es', 'defaultAudioLanguage': 'es',
        },
        'status': estado,
    }

    h = {'Authorization': f'Bearer {acceso()}'}

    if args.visibilidad:
        # Para la prueba de punta a punta: la web sólo muestra los episodios PÚBLICOS, así que
        # la única forma de comprobar que el circuito llega hasta la landing es hacerlo público
        # un rato. Y volver a esconderlo es este mismo comando con «private».
        video_id = (datos.get('youtube') or {}).get('video_id')
        if not video_id:
            raise SystemExit('❌ Ese episodio todavía no se subió.')
        actual = revisar(requests.get(f'{API}/videos', headers=h, timeout=30,
                                      params={'part': 'status', 'id': video_id}),
                         'leyendo el video')['items'][0]
        estado_nuevo = {**actual['status'], 'privacyStatus': args.visibilidad}
        estado_nuevo.pop('publishAt', None)          # no se puede tener fecha y público a la vez
        revisar(requests.put(f'{API}/videos', timeout=60, params={'part': 'status'},
                             headers={**h, 'Content-Type': 'application/json'},
                             data=json.dumps({'id': video_id, 'status': estado_nuevo}).encode()),
                'cambiando la visibilidad')
        anotar(carpeta, {'estado': args.visibilidad, 'estreno': None})
        print(f'✅ {video_id} ahora es {args.visibilidad.upper()}')
        if args.visibilidad == 'public':
            print('   🔴 Acordate de volverlo a privado si era una prueba: '
                  '--visibilidad private')
        return

    if args.solo_textos:
        # Los textos se corrigen cuantas veces haga falta sin volver a mandar el archivo: el
        # video pesa 2,4 GB y la descripción pesa 2 KB. Es lo que hace que subir temprano y
        # terminar los textos después no cueste nada.
        video_id = (datos.get('youtube') or {}).get('video_id')
        if not video_id:
            raise SystemExit('❌ Ese episodio todavía no se subió.')
        actual = revisar(requests.get(f'{API}/videos', headers=h, timeout=30,
                                      params={'part': 'snippet,status', 'id': video_id}),
                         'leyendo el video')['items'][0]
        nuevo = {'id': video_id, 'snippet': {**actual['snippet'], **cuerpo['snippet']}}
        revisar(requests.put(f'{API}/videos', timeout=60, params={'part': 'snippet'},
                             headers={**h, 'Content-Type': 'application/json'},
                             data=json.dumps(nuevo).encode()),
                'corrigiendo los textos')
        print(f'✅ Textos corregidos en https://youtu.be/{video_id}')
        print(f'   título: {cuerpo["snippet"]["title"]}')
        print(f'   descripción: {len(cuerpo["snippet"]["description"])} caracteres · '
              f'{len(datos["capitulos"])} capítulos')
        return

    if args.completar:
        video_id = (datos.get('youtube') or {}).get('video_id')
        if not video_id:
            raise SystemExit('❌ No hay ningún video subido de este episodio para completar.')
        print(f'🔁 Completando lo que faltó de {video_id} (no se vuelve a subir el archivo).')
    else:
        print(f'⬆️  Subiendo {video.name} ({video.stat().st_size // 1048576} MB). '
              f'Va en privado{", estreno " + args.programar if args.programar else ""}.')
        video_id = subir_video(h, video, cuerpo)
        print(f'✅ Video {video_id}')
        # 🔴 Se guarda ANTES de los pasos secundarios. Si algo falla después, el id ya quedó
        # anotado y nadie vuelve a subir 2,4 GB de más.
        anotar(carpeta, {'video_id': video_id, 'url': f'https://youtu.be/{video_id}',
                         'subido': datetime.now().isoformat(timespec='seconds')})

    # Cada paso se intenta por separado y lo que falle se anota, no corta el resto.
    faltaron = []

    def paso(nombre, fn):
        try:
            fn()
            print(f'   ✅ {nombre}')
            return True
        except PasoFallido as e:
            print(f'   ❌ no se pudo poner {e}')
            faltaron.append(nombre)
            return False

    hay_miniatura = False
    if miniatura.exists():
        hay_miniatura = paso('miniatura', lambda: poner_miniatura(h, video_id, miniatura))
    else:
        print(f'   ⚠️  sin miniatura: no existe {miniatura.name}')
        faltaron.append('miniatura')

    if srt.exists():
        paso('subtítulos', lambda: poner_subtitulos(h, video_id, srt))

    lista_id = lista_del_programa(h)
    if paso(f'agregado a la lista «{LISTA}»', lambda: agregar_a_lista(h, lista_id, video_id)):
        marcar_como_podcast(h, lista_id)

    anotar(carpeta, {'video_id': video_id, 'url': f'https://youtu.be/{video_id}',
                     'estreno': args.programar,
                     'estado': 'programado' if args.programar else 'privado',
                     'falta': faltaron, 'miniatura_puesta': hay_miniatura})
    print(f'\n🔗 https://youtu.be/{video_id}  (privado: solo lo ves vos)')
    if faltaron:
        print(f'⚠️  Quedó sin: {", ".join(faltaron)}. Cuando se resuelva, correr lo mismo '
              f'con --completar: NO vuelve a subir el video.')


if __name__ == '__main__':
    sys.exit(main())
