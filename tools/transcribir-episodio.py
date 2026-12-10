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
    'Capital Federal, Ciudad de Buenos Aires, zona norte.'
)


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

    (salida / 'transcripcion.txt').write_text(
        '\n'.join(f"[{hhmmss(t['start'])}] {t['text'].strip()}" for t in tramos),
        encoding='utf-8',
    )
    (salida / 'texto.txt').write_text(r['text'].strip(), encoding='utf-8')
    (salida / 'subtitulos.srt').write_text(
        '\n'.join(
            f"{i}\n{hhmmss(t['start'], True)} --> {hhmmss(t['end'], True)}\n{t['text'].strip()}\n"
            for i, t in enumerate(tramos, 1)
        ),
        encoding='utf-8',
    )

    print(f'    listo: {len(tramos)} tramos → {salida}', flush=True)
    return salida


if __name__ == '__main__':
    if not sys.argv[1:]:
        sys.exit(__doc__)
    videos = (
        sorted(EPISODIOS.glob('*.mp4'))
        if sys.argv[1] == '--todos'
        else [pathlib.Path(sys.argv[1])]
    )
    for v in videos:
        transcribir(v)
