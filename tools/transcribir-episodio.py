#!/usr/bin/env python3
"""
Transcribe un episodio de Detrás del Cartel, CON TIEMPOS.

Por qué no se usa `motor/dictar.py` del Estudio: ese está hecho para audios cortos
del chat y solo imprime el texto, sin marcas de tiempo. Para los capítulos de YouTube
hacen falta los minutos exactos en que arranca cada bloque, así que acá se piden los
segmentos y se guardan tres cosas:

  transcripcion.txt  cada tramo con su minuto — es lo que se cruza con la escaleta
  subtitulos.srt     la pista de subtítulos para subir a YouTube
  texto.txt          el texto corrido, para leerlo de un tirón

Todo local (mlx-whisper), 0 tokens, sin mandar el audio a ningún servicio.

El VOCABULARIO de abajo es lo que mejora de verdad el resultado: sin él, los nombres
propios salen mal («Miascovsky» y «Bryn» son los que más sufren) y los automáticos de
YouTube cometen justamente ese error.

Uso:
    python3 tools/transcribir-episodio.py "<ruta del .mp4>"
    python3 tools/transcribir-episodio.py --todos     (los tres capítulos)
"""
import pathlib
import re
import subprocess
import sys
import tempfile

EPISODIOS = pathlib.Path(
    '/Users/victormiascovsky/Library/Mobile Documents/com~apple~CloudDocs/'
    'Personales/Detras del cartel/Episodios'
)

# Nombres y términos que se dicen en el podcast. Sin esto salen mal escritos.
VOCABULARIO = (
    'Detrás del Cartel, Víctor Miascovsky, Daniel Bryn, Inmovalue, consultor inmobiliario, '
    'corredor inmobiliario, martillero, tasación, escritura, boleto, autorización exclusiva, '
    'comisión, honorarios, expensas, contrafrente, ambientes, metro cuadrado, dueño directo, '
    'Belgrano, Palermo, Caballito, Núñez, Villa Urquiza, Vicente López, Pilar, Nordelta, '
    'Capital Federal, Ciudad de Buenos Aires, zona norte, Zipcode.'
)

# 🔴 CORRECCIONES FIJAS. El vocabulario de arriba ayuda, pero no alcanza: Whisper igual
# escribió «Daniel Brin», «Zipcoach», «Zipco» y «Detrás del Cártel» (Vic, 10-12-2026, leyendo
# los subtítulos del CAP 01 ya subido). Son nombres propios: no se adivinan, se corrigen.
# Se aplican SIEMPRE, a la transcripción y a los subtítulos, de este episodio y de los que
# vengan. Agregar acá cualquier nombre que vuelva a salir mal.
CORRECCIONES = [
    (r'\bDaniel\s+Brin\b', 'Daniel Bryn'),
    (r'\bBrin\b', 'Bryn'),
    (r'\bZip\s?coach\b', 'Zipcode'),
    (r'\bZipco\b', 'Zipcode'),
    (r'\bZip\s?code\b', 'Zipcode'),
    (r'\bCártel\b', 'Cartel'),
    (r'\bcártel\b', 'cartel'),
    (r'\bMiascovski\b|\bMiascovsky\b|\bMascovsky\b', 'Miascovsky'),
    (r'\bInmovalue\b|\bInmo\s?Value\b', 'Inmovalue'),
    (r'detrase?\s?de?l?\s?cartel\.com', 'detrasdelcartel.com'),
    (r'\bApple\s+Music\b', 'Apple Podcasts'),   # el podcast está en Podcasts, no en Music
    (r'declaratoria\s+de\s+detenidos', 'declaratoria de herederos'),
]


def corregir(texto: str) -> str:
    for patron, bueno in CORRECCIONES:
        texto = re.sub(patron, bueno, texto)
    return texto


def hhmmss(segundos: float, con_coma: bool = False) -> str:
    """08:42 para los capítulos; 00:08:42,500 para el .srt."""
    h, resto = divmod(int(segundos), 3600)
    m, s = divmod(resto, 60)
    if con_coma:
        ms = int((segundos - int(segundos)) * 1000)
        return f'{h:02d}:{m:02d}:{s:02d},{ms:03d}'
    return f'{h:02d}:{m:02d}:{s:02d}' if h else f'{m:02d}:{s:02d}'


def transcribir(video: pathlib.Path) -> pathlib.Path:
    import mlx_whisper

    salida = video.parent / '_material' / video.stem.replace(' - V1', '')
    salida.mkdir(parents=True, exist_ok=True)

    print(f'  {video.name}')
    with tempfile.TemporaryDirectory() as tmp:
        wav = pathlib.Path(tmp) / 'a.wav'
        print('    sacando el audio…', flush=True)
        subprocess.run(
            ['ffmpeg', '-v', 'error', '-y', '-i', str(video), '-ac', '1', '-ar', '16000', str(wav)],
            check=True,
        )
        print('    transcribiendo (tarda varios minutos)…', flush=True)
        r = mlx_whisper.transcribe(
            str(wav),
            path_or_hf_repo='mlx-community/whisper-large-v3-turbo',
            language='es',
            initial_prompt=VOCABULARIO,
            word_timestamps=False,
        )

    tramos = r.get('segments', [])
    for tr in tramos:
        tr['text'] = corregir(tr['text'])

    (salida / 'transcripcion.txt').write_text(
        '\n'.join(f"[{hhmmss(t['start'])}] {t['text'].strip()}" for t in tramos),
        encoding='utf-8',
    )
    (salida / 'texto.txt').write_text(corregir(r['text'].strip()), encoding='utf-8')
    (salida / 'subtitulos.srt').write_text(
        recortar_srt('\n'.join(
            f"{i}\n{hhmmss(t['start'], True)} --> {hhmmss(t['end'], True)}\n{t['text'].strip()}\n"
            for i, t in enumerate(tramos, 1)
        )),
        encoding='utf-8',
    )

    (salida / 'subtitulos.vtt').write_text(
        a_vtt((salida / 'subtitulos.srt').read_text(encoding='utf-8')), encoding='utf-8')

    print(f'    listo: {len(tramos)} tramos → {salida}', flush=True)
    return salida


# 🔴 SUBTÍTULOS CORTOS. Whisper entrega frases enteras —una llegaba a 310 caracteres— y yo
# las ponía tal cual: en pantalla salían tres y cuatro renglones que tapan los textos del
# propio video (Vic, 10-12-2026, mirando el reproductor de la web). El estándar de
# subtitulado son 1 o 2 renglones de unos 42 caracteres: eso es lo que se alcanza a leer
# mientras la persona habla.
ANCHO_RENGLON = 42
MAXIMO_POR_CARTEL = ANCHO_RENGLON * 2


def partir(texto: str, tope: int) -> list[str]:
    """Parte en trozos de como mucho `tope` caracteres, cortando entre palabras."""
    if len(texto) <= tope:
        return [texto]
    trozos, actual = [], ''
    for palabra in texto.split():
        if actual and len(actual) + 1 + len(palabra) > tope:
            trozos.append(actual)
            actual = palabra
        else:
            actual = f'{actual} {palabra}'.strip()
    if actual:
        trozos.append(actual)
    return trozos


def dos_renglones(texto: str) -> str:
    """Un cartel de 1 o 2 renglones. El corte busca el medio, no el final."""
    if len(texto) <= ANCHO_RENGLON:
        return texto
    palabras, mitad, largo = texto.split(), [], 0
    objetivo = len(texto) / 2
    for i, w in enumerate(palabras):
        largo += len(w) + 1
        if largo >= objetivo:
            mitad = [' '.join(palabras[:i + 1]), ' '.join(palabras[i + 1:])]
            break
    return '\n'.join(x for x in mitad if x) if mitad else texto


def recortar_srt(contenido: str) -> str:
    """
    Vuelve a cortar un .srt ya hecho: los carteles largos se parten en varios, repartiendo
    el tiempo en proporción a lo que ocupa cada trozo. No hace falta volver a transcribir.
    """
    def a_segundos(marca):
        h, m, resto = marca.split(':')
        s, ms = resto.split(',')
        return int(h) * 3600 + int(m) * 60 + int(s) + int(ms) / 1000

    def a_marca(seg):
        h, resto = divmod(seg, 3600)
        m, s = divmod(resto, 60)
        return f'{int(h):02d}:{int(m):02d}:{int(s):02d},{int(round((s % 1) * 1000)):03d}'

    salida, n = [], 1
    for bloque in contenido.strip().split('\n\n'):
        # 🔴 Tolerante a carteles vacíos: Whisper deja alguno sin texto y eso mete una línea
        # en blanco de más que parte el archivo en un lugar equivocado.
        partes = bloque.strip().split('\n', 2)
        if len(partes) < 3 or '-->' not in partes[1]:
            continue
        if not partes[2].strip():
            continue
        desde, hasta = [a_segundos(x.strip()) for x in partes[1].split('-->')]
        texto = ' '.join(partes[2].split())
        trozos = partir(texto, MAXIMO_POR_CARTEL)
        total = sum(len(x) for x in trozos) or 1
        inicio = desde
        for trozo in trozos:
            duracion = (hasta - desde) * len(trozo) / total
            fin = min(hasta, inicio + duracion)
            salida.append(f'{n}\n{a_marca(inicio)} --> {a_marca(fin)}\n{dos_renglones(trozo)}\n')
            inicio, n = fin, n + 1
    return '\n'.join(salida)


# 🔴 LOS SUBTÍTULOS VAN ARRIBA. Probado en el CAP 01 el 10-12-2026, sobre el video real:
# YouTube guarda la posición del WebVTT (devolvió los 696 carteles con `line:0%`) Y el
# reproductor la respeta. Vic lo miró: *"quedó todo arriba y bien porque no interfiere con
# nada"*.
# Por qué importa: abajo es donde la edición pone los rótulos con los nombres de los
# conductores, y los subtítulos se los montaban encima. Arriba no hay nada.
# No está en la documentación de YouTube, ni a favor ni en contra: se comprobó mirándolo.
# El .srt no se toca —sirve para todo lo demás—; el .vtt es el que se sube.
ARRIBA = 'line:0% position:50% align:center'


def a_vtt(srt: str) -> str:
    """Pasa el .srt a WebVTT pidiendo que los carteles se dibujen arriba del cuadro."""
    salida = ['WEBVTT', '']
    for bloque in srt.strip().split('\n\n'):
        partes = bloque.strip().split('\n', 2)
        if len(partes) < 3 or '-->' not in partes[1] or not partes[2].strip():
            continue
        salida.append(f"{partes[1].replace(',', '.').strip()} {ARRIBA}")
        salida.append(partes[2])
        salida.append('')
    return '\n'.join(salida)


def corregir_lo_ya_hecho() -> None:
    """
    Pasa las correcciones por lo que YA está transcrito, sin volver a transcribir.

    Transcribir un capítulo tarda varios minutos de máquina; arreglar «Brin» por «Bryn» tarda
    milisegundos. Cuando aparece un nombre nuevo mal escrito se agrega a CORRECCIONES y se
    corre esto: quedan arreglados todos los episodios de una.
    """
    material = EPISODIOS / '_material'
    for carpeta in sorted(p for p in material.iterdir() if p.is_dir()):
        for archivo in ('transcripcion.txt', 'texto.txt', 'subtitulos.srt'):
            f = carpeta / archivo
            if not f.exists():
                continue
            antes = f.read_text(encoding='utf-8')
            despues = corregir(antes)
            if archivo == 'subtitulos.srt':
                despues = recortar_srt(despues)
            if antes != despues:
                cambios = sum(1 for a, b in zip(antes.split('\n'), despues.split('\n')) if a != b)
                f.write_text(despues, encoding='utf-8')
                print(f'  ✅ {carpeta.name}/{archivo}: {cambios} líneas corregidas')
        srt = carpeta / 'subtitulos.srt'
        if srt.exists():
            (carpeta / 'subtitulos.vtt').write_text(
                a_vtt(srt.read_text(encoding='utf-8')), encoding='utf-8')
            print(f'  ✅ {carpeta.name}/subtitulos.vtt: rehecho (carteles arriba)')
    print('🔴 Los subtítulos que ya estén en YouTube hay que volver a cargarlos: '
          'subir-episodio.py --completar')


if __name__ == '__main__':
    if not sys.argv[1:]:
        sys.exit(__doc__)
    if sys.argv[1] == '--corregir':
        corregir_lo_ya_hecho()
        sys.exit()
    videos = (
        sorted(EPISODIOS.glob('*.mp4'))
        if sys.argv[1] == '--todos'
        else [pathlib.Path(sys.argv[1])]
    )
    for v in videos:
        transcribir(v)
