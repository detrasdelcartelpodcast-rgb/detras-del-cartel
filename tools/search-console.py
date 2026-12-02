#!/usr/bin/env python3
"""
Search Console de detrasdelcartel.com — lectura desde la terminal.

POR QUÉ UN SCRIPT PROPIO Y NO EL DE INMOVALUE (_scripts/gsc_search_console.py):
ese usa el token de la cuenta de Inmovalue y el client_id del proyecto de Google
Cloud de Inmovalue. Esta app no comparte cuentas ni credenciales con el ecosistema
(regla del HANDOVER), así que usa las credenciales del proyecto de Google Cloud
PROPIO del podcast y guarda su token en un archivo aparte.

PREPARACIÓN (una sola vez; hace falta el Gmail del podcast):
  1. https://console.cloud.google.com/apis/library/searchconsole.googleapis.com
     → proyecto `detras-del-cartel` → HABILITAR.
  2. https://console.cloud.google.com/apis/credentials
     → Crear credenciales → ID de cliente de OAuth → tipo **Aplicación de escritorio**
     → nombre: "Search Console Detrás del Cartel" → Crear.
  3. Copiar el ID de cliente y el secreto a ~/.gsc-detrasdelcartel.json así:
       {"client_id": "...", "client_secret": "..."}
     (ese archivo queda solo en la Mac, nunca en el repositorio)
  4. python3 tools/search-console.py autorizar
     → abre el navegador: elegir el Gmail DEL PODCAST, no el de Inmovalue.

USO:
  python3 tools/search-console.py            # estado de indexación y sitemaps
  python3 tools/search-console.py consultas  # qué se buscó para llegar al sitio
"""
import json
import os
import secrets
import sys
import webbrowser
from datetime import date, timedelta
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import parse_qs, urlencode, urlparse

import requests

CREDENCIALES = os.path.expanduser('~/.gsc-detrasdelcartel.json')
TOKEN = os.path.expanduser('~/.gsc-detrasdelcartel-token.json')
SITIO = 'https://detrasdelcartel.com/'   # propiedad de PREFIJO (se verificó por archivo HTML)
SCOPE = 'https://www.googleapis.com/auth/webmasters.readonly'
PUERTO = 8736


def cargar(ruta, que):
    if not os.path.exists(ruta):
        sys.exit(f'Falta {ruta} ({que}). Leé la cabecera de este archivo.')
    with open(ruta) as f:
        return json.load(f)


def autorizar():
    cred = cargar(CREDENCIALES, 'las credenciales del proyecto de Google Cloud del podcast')
    estado = secrets.token_urlsafe(16)
    redirect = f'http://localhost:{PUERTO}'
    url = 'https://accounts.google.com/o/oauth2/v2/auth?' + urlencode({
        'client_id': cred['client_id'], 'redirect_uri': redirect, 'response_type': 'code',
        'scope': SCOPE, 'access_type': 'offline', 'prompt': 'consent', 'state': estado,
    })
    print('Se abre el navegador. ELEGÍ EL GMAIL DEL PODCAST, no el de Inmovalue.\n')
    codigo = {}

    class Mano(BaseHTTPRequestHandler):
        def do_GET(self):
            q = parse_qs(urlparse(self.path).query)
            self.send_response(200)
            self.send_header('Content-Type', 'text/html; charset=utf-8')
            self.end_headers()
            if q.get('state', [''])[0] != estado:
                self.wfile.write('<p>Pedido no reconocido.</p>'.encode())
                return
            codigo['v'] = q.get('code', [''])[0]
            self.wfile.write('<p>Listo. Cerrá esta pestaña.</p>'.encode())

        def log_message(self, *a):
            pass

    webbrowser.open(url)
    HTTPServer(('localhost', PUERTO), Mano).handle_request()
    if not codigo.get('v'):
        sys.exit('No llegó el código de autorización.')

    r = requests.post('https://oauth2.googleapis.com/token', data={
        'code': codigo['v'], 'client_id': cred['client_id'], 'client_secret': cred['client_secret'],
        'redirect_uri': redirect, 'grant_type': 'authorization_code',
    }, timeout=30)
    r.raise_for_status()
    datos = r.json() | {'client_id': cred['client_id'], 'client_secret': cred['client_secret']}
    with open(TOKEN, 'w') as f:
        json.dump(datos, f)
    os.chmod(TOKEN, 0o600)
    print(f'Token guardado en {TOKEN}. Ya se puede consultar.')


def encabezado():
    t = cargar(TOKEN, 'el token: corré primero `autorizar`')
    r = requests.post('https://oauth2.googleapis.com/token', data={
        'refresh_token': t['refresh_token'], 'client_id': t['client_id'],
        'client_secret': t['client_secret'], 'grant_type': 'refresh_token',
    }, timeout=30)
    r.raise_for_status()
    return {'Authorization': f"Bearer {r.json()['access_token']}"}


def estado():
    h = encabezado()
    sitios = requests.get('https://www.googleapis.com/webmasters/v3/sites', headers=h, timeout=30).json()
    print('Propiedades que ve esta cuenta:')
    for s in sitios.get('siteEntry', []):
        print(f"  {s['siteUrl']}  ({s['permissionLevel']})")

    print('\nSitemaps:')
    sm = requests.get(f'https://www.googleapis.com/webmasters/v3/sites/{requests.utils.quote(SITIO, safe="")}/sitemaps',
                      headers=h, timeout=30).json()
    if not sm.get('sitemap'):
        print('  NINGUNO ENVIADO — Google no se entera de las páginas nuevas por esta vía.')
    for s in sm.get('sitemap', []):
        print(f"  {s['path']}")
        print(f"    enviado: {s.get('lastSubmitted', '—')[:10]} · leído: {s.get('lastDownloaded', '—')[:10]}")
        print(f"    avisos: {s.get('warnings', 0)} · errores: {s.get('errors', 0)}")
        for c in s.get('contents', []):
            print(f"    direcciones declaradas: {c.get('submitted')} · indexadas: {c.get('indexed', '—')}")

    # La API no da la cobertura por página (eso es solo del panel), pero si hubo alguna
    # impresión en los últimos 90 días es prueba de que está indexado.
    hasta = date.today()
    desde = hasta - timedelta(days=90)
    r = requests.post(
        f'https://www.googleapis.com/webmasters/v3/sites/{requests.utils.quote(SITIO, safe="")}/searchAnalytics/query',
        headers=h, json={'startDate': str(desde), 'endDate': str(hasta), 'dimensions': ['page'], 'rowLimit': 25},
        timeout=30).json()
    filas = r.get('rows', [])
    print(f'\nPáginas que aparecieron en Google (últimos 90 días): {len(filas)}')
    if not filas:
        print('  Ninguna todavía. Puede ser que falte que Google pase, o que no indexó.')
    for f in filas:
        print(f"  {f['keys'][0]}")
        print(f"    apariciones: {int(f['impressions'])} · clics: {int(f['clicks'])} · posición media: {f['position']:.1f}")


def consultas():
    h = encabezado()
    hasta = date.today()
    desde = hasta - timedelta(days=90)
    r = requests.post(
        f'https://www.googleapis.com/webmasters/v3/sites/{requests.utils.quote(SITIO, safe="")}/searchAnalytics/query',
        headers=h, json={'startDate': str(desde), 'endDate': str(hasta), 'dimensions': ['query'], 'rowLimit': 50},
        timeout=30).json()
    filas = r.get('rows', [])
    print(f'Búsquedas que mostraron el sitio (últimos 90 días): {len(filas)}')
    for f in filas:
        print(f"  {f['keys'][0]:<45} apariciones {int(f['impressions']):>4} · clics {int(f['clicks']):>3} · posición {f['position']:.1f}")


if __name__ == '__main__':
    orden = sys.argv[1] if len(sys.argv) > 1 else 'estado'
    {'autorizar': autorizar, 'estado': estado, 'consultas': consultas}.get(orden, estado)()
