#!/usr/bin/env python3
"""
En qué anda YouTube con un episodio ya subido: procesamiento, calidades listas y qué le falta.

🔴 Por qué existe (Vic, 10-12-2026): subió el CAP 01, lo abrió, lo vio en baja resolución y lo
borró pensando que se había subido mal. No se había subido mal. YouTube procesa primero las
resoluciones bajas y recién después las altas, y en un video de 22 minutos a 60 cuadros eso
puede tardar horas. Adivinar mirando el reproductor lleva a borrar un archivo de 2,4 GB por
nada; esto se lo pregunta a YouTube.

Uso:
  python3 tools/estado-episodio.py --episodio "DETRAS DEL CARTEL - CAP 01"
"""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path

import requests

MATERIAL = Path('/Users/victormiascovsky/Library/Mobile Documents/com~apple~CloudDocs/'
                'Personales/Detras del cartel/Episodios/_material')
TOKEN = Path(os.path.expanduser('~/.youtube-podcast-token.json'))
API = 'https://www.googleapis.com/youtube/v3'

# Lo que devuelve la API, en castellano.
SUBIDA = {'uploaded': 'subido', 'processed': 'procesado', 'failed': 'falló',
          'rejected': 'rechazado por YouTube', 'deleted': 'borrado'}
PROCESO = {'processing': 'procesando', 'succeeded': 'terminado', 'failed': 'falló',
           'terminated': 'interrumpido'}


def acceso() -> str:
    d = json.loads(TOKEN.read_text())
    t = requests.post('https://oauth2.googleapis.com/token', timeout=30, data={
        'client_id': d['client_id'], 'client_secret': d['client_secret'],
        'refresh_token': d['refresh_token'], 'grant_type': 'refresh_token'}).json()
    if 'access_token' not in t:
        raise SystemExit('❌ El permiso no se pudo renovar. Correr tools/youtube-auth.py')
    return t['access_token']


def main():
    p = argparse.ArgumentParser(description='Estado de un episodio en YouTube')
    p.add_argument('--episodio', required=True)
    args = p.parse_args()

    archivo = MATERIAL / args.episodio / 'publicacion.json'
    datos = json.loads(archivo.read_text(encoding='utf8'))
    yt = datos.get('youtube') or {}
    if not yt.get('video_id'):
        raise SystemExit('❌ Ese episodio todavía no se subió.')

    h = {'Authorization': f'Bearer {acceso()}'}
    r = requests.get(f'{API}/videos', headers=h, timeout=30, params={
        'part': 'status,processingDetails,contentDetails,snippet,fileDetails',
        'id': yt['video_id']})
    items = r.json().get('items', [])
    if not items:
        raise SystemExit(f'❌ YouTube no encuentra {yt["video_id"]}: lo borraron o lo retiraron.')
    v = items[0]
    est, proc = v['status'], v.get('processingDetails', {})

    print(f'\n🔗 {yt["url"]}')
    print(f'   {v["snippet"]["title"]}')
    print(f'   visibilidad: {est.get("privacyStatus")}'
          + (f' · estreno {est["publishAt"]}' if est.get('publishAt') else ''))
    print(f'   subida: {SUBIDA.get(est.get("uploadStatus"), est.get("uploadStatus"))}')
    if est.get('rejectionReason'):
        print(f'   🔴 rechazado por: {est["rejectionReason"]}')

    estado_proc = proc.get('processingStatus')
    print(f'   procesamiento: {PROCESO.get(estado_proc, estado_proc)}', end='')
    avance = proc.get('processingProgress') or {}
    if avance.get('partsTotal'):
        hechas, total = int(avance.get('partsProcessed', 0)), int(avance['partsTotal'])
        print(f' · {hechas * 100 // total}%', end='')
        if avance.get('timeLeftMs'):
            print(f' · faltan ~{int(avance["timeLeftMs"]) // 60000} min', end='')
    print()

    # 🔴 LA PREGUNTA QUE IMPORTA: ¿ya está la alta definición?
    definicion = v.get('contentDetails', {}).get('definition')
    if estado_proc == 'succeeded':
        print('   ✅ YouTube terminó de procesarlo: todas las calidades deberían estar.')
    else:
        print('   ⏳ Mientras procesa, el reproductor sólo ofrece resoluciones bajas. '
              'No es un problema de la subida.')
    print(f'   definición que informa YouTube: {definicion}')

    if yt.get('falta'):
        print(f'   ⚠️  quedó sin: {", ".join(yt["falta"])} (correr subir-episodio.py --completar)')
    print()


if __name__ == '__main__':
    main()
