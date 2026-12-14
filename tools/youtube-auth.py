#!/usr/bin/env python3
"""
Autoriza al programa a SUBIR al canal del podcast. Se corre UNA SOLA VEZ, y lo corre Vic.

🔴 Por qué no lo puede hacer un programa solo: el login de Google es el login de Google. Lo
único que hace falta de Vic en todo el proceso de publicación son estos dos minutos.

Mismo patrón que `_scripts/youtube_auth_setup.py` (el de las métricas), con dos diferencias:
  · Los permisos son de ESCRITURA, porque hay que subir el video, ponerle la miniatura, los
    subtítulos y meterlo en la lista del podcast.
  · La cuenta es la DEL PODCAST, no la de InmoValue. En la pantalla de Google hay que elegir
    `detrasdelcartelpodcast@gmail.com` y, si pregunta por canal, el de Detrás del Cartel.

El token queda en ~/.youtube-podcast-token.json con permisos 600, fuera de todo repo, y no se
imprime nunca. El client_id/client_secret se reusan del cliente de Google Cloud que ya existe.

Uso (en la terminal de Vic, una sola vez):
    .../.venv/bin/python tools/youtube-auth.py
"""

import json
import os
import secrets
import webbrowser
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import parse_qs, urlencode, urlparse

import requests

# 🔴 CREDENCIAL PROPIA DEL PODCAST, no la de InmoValue (Vic, 10-12-2026, al ver la pantalla
# de Google: *"no quedó bien, porque me mezcla InmoValue Analytics con Detrás del Cartel"*).
# Tenía razón, y había un problema peor que el nombre:
#   · El nombre que muestra Google («para ir a X») sale de la PANTALLA DE CONSENTIMIENTO DEL
#     PROYECTO, no de la credencial. Reusando el proyecto de Analytics, la cuenta del podcast
#     le daría permiso de subir videos a una app llamada «InmoValue Analytics».
#   · Y si el proyecto está en estado «Testing», Google hace que el permiso VENZA A LOS 7
#     DÍAS. Sólo «In production» da un permiso que no vence.
# Por eso: proyecto propio del podcast, consentimiento con su nombre, y en producción.
CLIENTE = os.path.expanduser('~/.detrasdelcartel-oauth-client.json')
DESTINO = os.path.expanduser('~/.youtube-podcast-token.json')

# 🔴 El puerto NO se fija a mano: se pide uno libre al sistema (puerto 0) y recién después se
# arma la dirección de vuelta y se abre el navegador. Primero quedó fijo en 8736, ya lo usaba
# otro proceso de la máquina, y como el navegador se abría ANTES de levantar el servidor, Vic
# se encontró con una pantalla de Google que no tenía a dónde volver (10-12-2026).
# Para un cliente de «app de escritorio», Google acepta cualquier puerto de localhost.

COMO_CREARLO = """
❌ Falta la credencial propia del podcast: ~/.detrasdelcartel-oauth-client.json

Se crea una sola vez, es gratis y son unos minutos. 🔴 Hacelo logueado con la cuenta DEL
PODCAST (detrasdelcartelpodcast@gmail.com), no con la de InmoValue:

 1. Proyecto nuevo:  https://console.cloud.google.com/projectcreate
    Nombre: «Detras del Cartel»

 2. Habilitar la API:  APIs y servicios → Biblioteca → «YouTube Data API v3» → Habilitar

 3. Pantalla de consentimiento:  APIs y servicios → Pantalla de consentimiento OAuth
    · Tipo: Externo
    · Nombre de la app: «Detras del Cartel»   ← ESTE es el nombre que vas a ver al autorizar
    · Correo de asistencia y de contacto: el del podcast
    · 🔴 Estado de publicación: «PUBLICAR APP» (In production).
      Si queda en «Testing», el permiso se vence a los 7 días y hay que rehacerlo cada semana.
      Va a decir que la app no está verificada: está bien, es tuya y la usás vos solo.

 4. Credencial:  APIs y servicios → Credenciales → Crear credenciales →
    ID de cliente de OAuth → Tipo: «Aplicación de escritorio» → Crear.
    Descargá el JSON.

 5. Guardalo acá con este comando (cambiá la ruta por la del archivo que bajaste):

    python3 -c "import json,os,sys; d=json.load(open(sys.argv[1]))['installed']; \\
      p=os.path.expanduser('~/.detrasdelcartel-oauth-client.json'); \\
      fd=os.open(p,os.O_WRONLY|os.O_CREAT|os.O_TRUNC,0o600); \\
      os.fdopen(fd,'w').write(json.dumps({'client_id':d['client_id'],'client_secret':d['client_secret']})); \\
      print('guardado en',p)" ~/Downloads/client_secret_XXXX.json

 6. Volvé a correr esto.
"""

# youtube.upload: subir el video · youtube: miniatura, lista de reproducción y marcarla como
# podcast · youtube.force-ssl: cargar los subtítulos (captions.insert lo exige).
PERMISOS = [
    'https://www.googleapis.com/auth/youtube.upload',
    'https://www.googleapis.com/auth/youtube',
    'https://www.googleapis.com/auth/youtube.force-ssl',
    # 14-12-2026: retención y tiempo visto por episodio (YouTube Analytics, solo lectura). Lo usa lib/reels.js → traerYouTube.
    'https://www.googleapis.com/auth/yt-analytics.readonly',
]


def main():
    if not os.path.exists(CLIENTE):
        raise SystemExit(COMO_CREARLO)
    with open(CLIENTE) as f:
        base = json.load(f)
    client_id, client_secret = base['client_id'], base['client_secret']
    proyecto = client_id.split('-')[0]

    state = secrets.token_urlsafe(16)
    capturado: dict = {}

    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            qs = parse_qs(urlparse(self.path).query)
            self.send_response(200)
            self.send_header('Content-type', 'text/html; charset=utf-8')
            self.end_headers()
            if qs.get('state', [None])[0] != state:
                self.wfile.write('<h1>El state no coincide. Cerrá y probá de nuevo.</h1>'.encode())
                return
            if qs.get('code', [None])[0]:
                capturado['code'] = qs['code'][0]
                self.wfile.write('<h1>Listo. Ya podés cerrar esta pestaña.</h1>'.encode())
            else:
                capturado['error'] = qs.get('error', ['desconocido'])[0]
                self.wfile.write(f'<h1>No se pudo autorizar: {capturado["error"]}</h1>'.encode())

        def log_message(self, *a):
            pass

    # Primero el servidor, con el puerto que el sistema tenga libre; después el navegador.
    servidor = HTTPServer(('localhost', 0), Handler)
    redirect_uri = f'http://localhost:{servidor.server_address[1]}'
    url = 'https://accounts.google.com/o/oauth2/v2/auth?' + urlencode({
        'client_id': client_id, 'redirect_uri': redirect_uri, 'response_type': 'code',
        'scope': ' '.join(PERMISOS), 'access_type': 'offline', 'prompt': 'consent',
        'state': state,
    })

    print('\n🔴 Elegí la cuenta DEL PODCAST (detrasdelcartelpodcast@gmail.com), no la de InmoValue.')
    print('   Google va a pedir permiso para subir videos y administrar el canal. Es para eso.')
    print(f'\nSi no se abre el navegador, entrá acá:\n{url}\n', flush=True)
    webbrowser.open(url)

    while 'code' not in capturado and 'error' not in capturado:
        servidor.handle_request()

    if 'error' in capturado:
        print(f'❌ Google devolvió: {capturado["error"]}')
        if capturado['error'] == 'access_denied':
            print('   Si decía «acceso bloqueado / app no verificada»: en Google Cloud →')
            print('   Pantalla de consentimiento OAuth, agregá la cuenta del podcast como')
            print('   «usuario de prueba», y volvé a correr esto.')
        raise SystemExit(1)

    r = requests.post('https://oauth2.googleapis.com/token', timeout=30, data={
        'code': capturado['code'], 'client_id': client_id, 'client_secret': client_secret,
        'redirect_uri': redirect_uri, 'grant_type': 'authorization_code'})
    tok = r.json()
    if 'error' in tok:
        raise SystemExit(f'❌ {tok.get("error")}: {tok.get("error_description", "")}')
    if 'refresh_token' not in tok:
        raise SystemExit('⚠️  Google no mandó refresh_token. Revocá el acceso en '
                         'https://myaccount.google.com/permissions y volvé a correr esto.')

    datos = {'access_token': tok['access_token'], 'refresh_token': tok['refresh_token'],
             'token_type': tok.get('token_type'), 'client_id': client_id,
             'client_secret': client_secret, 'scopes': PERMISOS}
    fd = os.open(DESTINO, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, 'w') as f:
        json.dump(datos, f, indent=2)
    os.chmod(DESTINO, 0o600)
    print(f'\n✅ Permiso guardado en {DESTINO} (no se imprime ni va a ningún repo)')

    # ¿Quedó apuntando al canal correcto? Y si falta habilitar la API, el enlace exacto.
    h = {'Authorization': f'Bearer {tok["access_token"]}'}
    r = requests.get('https://www.googleapis.com/youtube/v3/channels', timeout=30, headers=h,
                     params={'part': 'id,snippet', 'mine': 'true'})
    if r.status_code == 403 and 'SERVICE_DISABLED' in r.text:
        print('\n⚠️  Falta habilitar YouTube Data API v3 en el proyecto:')
        print(f'   https://console.cloud.google.com/apis/library/youtube.googleapis.com?project={proyecto}')
        print('   Habilitala, esperá un minuto y volvé a correr esto.')
        raise SystemExit(1)
    canal = (r.json().get('items') or [{}])[0]
    nombre = canal.get('snippet', {}).get('title', '(sin nombre)')
    print(f'📺 Canal autorizado: {nombre}')
    if 'cartel' not in nombre.lower():
        print('🔴 OJO: ese no parece el canal del podcast. Revocá en '
              'https://myaccount.google.com/permissions y volvé a correr eligiendo el correcto.')


if __name__ == '__main__':
    main()
