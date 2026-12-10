#!/usr/bin/env python3
"""
Prueba de una miniatura en TODAS las plataformas y formatos donde va a aparecer.

🔴 Por qué existe (Vic, 10-12-2026: *"hacer todas las pruebas que haya que hacer antes de
validar algo"*, *"en todas las plataformas, en todos los formatos, cuadrados, rectangular"*):
una miniatura que se ve bárbara en el archivo puede ser ilegible donde la gente la ve de verdad.
El caso más duro no es YouTube: es **el reproductor embebido en la web del podcast en el
celular**, donde el botón rojo de play tapa el centro de la imagen.

Qué prueba, con medidas tomadas del navegador real (WebKit = el motor del iPhone), no estimadas:

  YouTube
    · Inicio del celular, ancho completo .......... 390 pt
    · Buscador / «a continuación» ................. 168 pt
    · Lista de episodios .......................... 120 pt
    · Grilla de escritorio ........................ 360 px
  Web del podcast (reproductor embebido de YouTube, CON el botón y los rótulos encima)
    · Celular (iPhone 15 Pro) ..................... 327 pt  ← el caso crítico
    · Escritorio .................................. 830 px
  Spotify y Apple Podcasts (formato CUADRADO)
    · Carátula del episodio ....................... 300 pt
    · Lista de episodios .......................... 120 pt

Los «calcos» del reproductor son capturas reales de un embed de YouTube al que se le sirvió
nuestra propia miniatura como póster (interceptando la imagen con Playwright). Viven en
`Miniaturas/_fuentes/CALCO_REPRODUCTOR_*.png`. Para rehacerlos: `tools/calco-reproductor.mjs` (la captura) y después
`tools/calco-restar.py` (le resta la miniatura original y deja sólo lo que dibuja YouTube).

Uso:
  python3 tools/prueba-miniatura.py --miniatura ".../MINIATURA_CAP01.jpg" [--salida hoja.jpg]
"""

from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

FUENTES = Path(
    "/Users/victormiascovsky/Library/Mobile Documents/com~apple~CloudDocs/"
    "Personales/Detras del cartel/Miniaturas/_fuentes"
)

# (rótulo, ancho en puntos, calco del reproductor o None, recorte cuadrado)
CASOS = [
    ("YouTube · inicio del celular", 390, None, False),
    ("YouTube · buscador", 168, None, False),
    ("YouTube · lista", 120, None, False),
    ("YouTube · escritorio", 360, None, False),
    ("WEB · reproductor en el celular", 327, "CALCO_REPRODUCTOR_CELULAR.png", False),
    ("WEB · reproductor en escritorio", 415, "CALCO_REPRODUCTOR_ESCRITORIO.png", False),
    ("Spotify/Apple · carátula", 300, None, True),
    ("Spotify/Apple · lista", 120, None, True),
]


def cuadrada(im: Image.Image) -> Image.Image:
    lado = min(im.size)
    izq = (im.width - lado) // 2
    return im.crop((izq, 0, izq + lado, lado))


def tapado(mini: Image.Image, calco_png: str) -> tuple[Image.Image, float]:
    """Pega encima el calco real del reproductor y devuelve cuánto de la imagen queda tapado."""
    calco = Image.open(FUENTES / calco_png).convert("RGBA")
    base = mini.convert("RGBA").resize(calco.size, Image.LANCZOS)
    base.alpha_composite(calco)
    alpha = np.asarray(calco.split()[3])
    return base.convert("RGB"), float((alpha > 120).mean() * 100)


def main():
    p = argparse.ArgumentParser(description="Prueba una miniatura en todos los tamaños reales")
    p.add_argument("--miniatura", required=True)
    p.add_argument("--salida", default=None, help="JPG de la hoja (default: al lado de la miniatura)")
    args = p.parse_args()

    ruta = Path(args.miniatura).expanduser()
    mini = Image.open(ruta).convert("RGB")
    salida = Path(args.salida) if args.salida else ruta.with_name(ruta.stem + "_PRUEBA.jpg")

    piezas = []
    for rotulo, ancho, calco, cuadra in CASOS:
        fuente = cuadrada(mini) if cuadra else mini
        if calco:
            compuesta, pct = tapado(fuente, calco)
            rotulo = f"{rotulo}  ({pct:.0f}% tapado)"
        else:
            compuesta, pct = fuente, 0.0
        alto = round(ancho * compuesta.height / compuesta.width)
        piezas.append((rotulo, compuesta.resize((ancho, alto), Image.LANCZOS)))

    # Hoja: tres columnas, filas del alto de la pieza más alta de cada fila
    COLS, MARGEN, SEP = 3, 28, 34
    filas = [piezas[i:i + COLS] for i in range(0, len(piezas), COLS)]
    ancho_hoja = MARGEN * 2 + max(sum(im.width for _, im in f) + SEP * (len(f) - 1) for f in filas)
    alto_hoja = MARGEN + sum(max(im.height for _, im in f) + 46 for f in filas)
    hoja = Image.new("RGB", (max(ancho_hoja, 980), alto_hoja), (14, 14, 14))
    d = ImageDraw.Draw(hoja)
    y = MARGEN
    for fila in filas:
        x = MARGEN
        for rotulo, im in fila:
            d.text((x, y), rotulo, fill=(205, 205, 205))
            hoja.paste(im, (x, y + 18))
            d.text((x, y + 22 + im.height), f"{im.width} pt", fill=(125, 125, 125))
            x += im.width + SEP
        y += max(im.height for _, im in fila) + 46
    hoja.save(salida, quality=95)
    print(f"✅ {salida}")
    for rotulo, im in piezas:
        print(f"  • {rotulo}")


if __name__ == "__main__":
    main()
