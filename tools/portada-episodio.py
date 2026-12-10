#!/usr/bin/env python3
"""
Portada CUADRADA del episodio — la que ven Spotify y Apple.

🔴 Por qué existe (Vic, 10-12-2026): *"no me cierra que todos los podcast de Apple y de
Spotify tengan siempre la misma portada"*. Y tiene razón: hay DOS niveles.
  · La portada del PROGRAMA: una sola, la cara del podcast. Ya existe y ya está cargada.
  · La portada del EPISODIO: una por capítulo. Es opcional —si falta, hereda la del
    programa— y es exactamente lo que esta herramienta genera.
Apple la toma del RSS a nivel episodio; Spotify deja subirla capítulo por capítulo, y esa
función es para programas alojados en Spotify, que es nuestro caso.

🔴 NO es la miniatura de YouTube recortada. Recortar 16:9 a cuadrado tira la mitad: o se
pierde el texto o se pierden los conductores. Es otra composición, con el mismo estilo.

Diferencias con la de YouTube, y por qué:
  · El texto va CENTRADO, no en el tercio izquierdo. El botón de play que obliga a dejar el
    centro vacío es cosa del reproductor de YouTube; en Spotify y Apple la portada se ve
    limpia, con los controles ABAJO de la imagen, no encima.
  · Se ve MUY chica (en la lista de Spotify son unos 56 px). Por eso manda el número: es lo
    único que se lee a ese tamaño. El resto es reconocimiento de marca.
  · Sale a 3000×3000, que es el tamaño que prefiere Apple (acepta de 1400 a 3000), en JPEG
    RGB y sin transparencia, como exige. Los recortes de las personas se agrandan para
    llegar a ese tamaño; se ve en el archivo si uno lo mira al 100 %, pero en pantalla la
    portada nunca se muestra a más de ~640 px, así que a la vista no cambia nada.

Uso:
  python3 tools/portada-episodio.py --episodio 01 --numero "95%" --frase "no se vende" \
      --figuras .../FOTOGRAMA_VICTOR.jpg .../FOTOGRAMA_DANIEL.jpg \
      --salida ".../Miniaturas/PORTADA_CAP01.jpg"
"""

from __future__ import annotations

import argparse
import importlib.util
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).parent))
from marca import COBRE, BLANCO, ROJO, ULTRALIGHT, LIGHT, MEDIUM   # noqa: E402
from marca import al_ancho, alto_de, escribir, lienzo, pegar_texto  # noqa: E402

LADO = 3000

# El recorte de personas y el encuadre ya están resueltos en la herramienta de la miniatura.
# Se reusan tal cual en vez de copiarlos: si mañana mejora el recorte, mejora en las dos.
_ruta = Path(__file__).parent / 'miniatura-episodio.py'
_spec = importlib.util.spec_from_file_location('miniatura_episodio', _ruta)
_mini = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_mini)

# Proporciones del cuadrado (fracción del lado).
# 🔴 El texto tiene que TERMINAR antes de donde empiezan las cabezas. En el primer intento
# el número ocupaba el 78 % del ancho, la frase roja caía sobre las frentes y quedaba
# ilegible. El programa lo avisa solo al final si se vuelven a pisar.
Y_ROTULO = 0.085
ALTO_FIGURA = 0.44          # las personas ocupan la franja de abajo
ANCHO_NUMERO = 0.56         # el dato grande
ANCHO_FRASE = 0.54          # la frase en rojo
ANCHO_ROTULO = 0.60         # «DETRÁS DEL CARTEL · EP NN»


def componer(episodio: str, numero: str, frase: str, figuras: list[Path], salida: Path) -> Path:
    import torch

    device = 'mps' if torch.backends.mps.is_available() else 'cpu'
    print(f'🚀 RobustVideoMatting en {device.upper()}…')
    modelo = torch.hub.load('PeterL1n/RobustVideoMatting', 'mobilenetv3', verbose=False)
    modelo = modelo.to(device).eval()

    base = lienzo(LADO, LADO)
    d = ImageDraw.Draw(base)

    # --- las personas, abajo, centradas y juntas --------------------------------
    alto_fig = int(LADO * ALTO_FIGURA)
    recortadas = [_mini.encuadrar(_mini.recortar_persona(Path(r), modelo, device), alto_fig)
                  for r in figuras]
    SOLAPE = int(alto_fig * 0.14)
    ancho_total = sum(f.width for f in recortadas) - SOLAPE * (len(recortadas) - 1)
    x = (LADO - ancho_total) // 2
    capa = Image.new('RGBA', (LADO, LADO), (0, 0, 0, 0))
    for i, fig in enumerate(recortadas):
        if i:
            # El borde interior se disuelve para que no se lea como dos fotos pegadas.
            fig = _mini.desvanecer_borde(fig, 'izquierda', ancho=int(alto_fig * 0.10))
        capa.alpha_composite(fig, (x, LADO - fig.height))
        print(f'  • {Path(figuras[i]).name} → {fig.width}x{fig.height} en x={x}')
        x += fig.width - SOLAPE
    base.alpha_composite(capa)

    # Velo oscuro de abajo hacia arriba: despega el texto de los hombros.
    alto_velo = int(LADO * 0.62)
    rampa = np.clip(np.linspace(-0.35, 1.0, alto_velo), 0, 1) ** 1.8 * 150
    velo = np.zeros((LADO, LADO), dtype=np.uint8)
    velo[LADO - alto_velo:, :] = rampa[:, None].astype('uint8')
    base = Image.composite(Image.new('RGBA', (LADO, LADO), (6, 18, 24, 255)),
                           base, Image.fromarray(velo))
    d = ImageDraw.Draw(base)

    # --- el texto, centrado y arriba --------------------------------------------
    rotulo = f'DETRÁS DEL CARTEL · EP {episodio}'
    f_rot, esp_rot = al_ancho(d, rotulo, MEDIUM, int(LADO * ANCHO_ROTULO),
                              espaciado_rel=0.34, maximo=130)
    f_num, _ = al_ancho(d, numero, ULTRALIGHT, int(LADO * ANCHO_NUMERO), maximo=1400)
    f_fra, _ = al_ancho(d, frase, LIGHT, int(LADO * ANCHO_FRASE), maximo=460)

    a_rot, a_num, a_fra = alto_de(f_rot, rotulo), alto_de(f_num, numero), alto_de(f_fra, frase)
    hueco1, hueco2 = int(a_num * 0.20), int(a_num * 0.15)

    y = int(LADO * Y_ROTULO)
    ancho_rot = sum(d.textlength(c, font=f_rot) for c in rotulo) + esp_rot * (len(rotulo) - 1)
    escribir(d, ((LADO - ancho_rot) / 2, y), rotulo, f_rot, COBRE, esp_rot)

    y += a_rot + hueco1
    pegar_texto(d, (LADO - d.textlength(numero, font=f_num)) / 2, y, numero, f_num, BLANCO)
    y += a_num + hueco2
    pegar_texto(d, (LADO - d.textlength(frase, font=f_fra)) / 2, y, frase, f_fra, ROJO)

    fin_texto = (y + a_fra) / LADO
    if fin_texto > 1 - ALTO_FIGURA + 0.06:
        print(f'⚠️  el texto llega al {fin_texto:.0%} y las cabezas empiezan al '
              f'{1 - ALTO_FIGURA:.0%}: revisá que no se pisen')

    salida = Path(salida)
    salida.parent.mkdir(parents=True, exist_ok=True)
    # 🔴 JPEG RGB y sin canal alfa: Apple rechaza la transparencia.
    base.convert('RGB').save(salida, quality=92, subsampling=0)

    # Hoja de control: la portada grande y, al lado, a los dos tamaños en que se ve de verdad.
    hoja = Image.new('RGB', (1500, 980), (18, 18, 18))
    grande = base.convert('RGB').resize((900, 900), Image.LANCZOS)
    hoja.paste(grande, (40, 40))
    d2 = ImageDraw.Draw(hoja)
    for i, (rot, lado_px) in enumerate((('Spotify · carátula  300 px', 300),
                                        ('Spotify · lista  56 px', 56))):
        y0 = 60 + i * 420
        hoja.paste(base.convert('RGB').resize((lado_px, lado_px), Image.LANCZOS), (1010, y0))
        d2.text((1010, y0 + lado_px + 14), rot, fill=(150, 150, 150))
    vista = salida.with_name(salida.stem + '_VISTA.jpg')
    hoja.save(vista, quality=92)

    print(f'✅ {salida}  ({LADO}×{LADO})')
    print(f'👁️  {vista}')
    return salida


def main():
    p = argparse.ArgumentParser(description='Portada cuadrada del episodio (Spotify y Apple)')
    p.add_argument('--episodio', required=True, help='Número de episodio, p. ej. 01')
    p.add_argument('--numero', required=True, help='El dato grande, p. ej. 95%%')
    p.add_argument('--frase', required=True, help='La frase en rojo, p. ej. «no se vende»')
    p.add_argument('--figuras', nargs='+', required=True, help='Fotogramas de los conductores')
    p.add_argument('--salida', required=True)
    args = p.parse_args()
    componer(args.episodio, args.numero, args.frase,
             [Path(f) for f in args.figuras], Path(args.salida))


if __name__ == '__main__':
    main()
