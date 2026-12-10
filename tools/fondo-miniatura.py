#!/usr/bin/env python3
"""
Fondo con el texto de la miniatura de un episodio — hecho por código, 0 tokens, sin depender
de ninguna IA ni de ninguna cuota.

🔴 Por qué por código y no con Nano Banana (Vic, 10-12-2026: *"¿por qué sólo lo tiene que hacer
Nano Banana? ¿No lo podés hacer vos? Así no dependemos de Nano Banana"*):
el diseño ya está DECIDIDO — tipografía, colores, jerarquía y las zonas seguras medidas sobre el
reproductor real. Lo que queda es ejecutarlo igual todas las veces, y eso lo hace mejor un
programa: mismas posiciones, mismos colores, un comando por episodio, sin cuota y sin paso manual.

El estilo sale de las placas gráficas del propio video (segundos 5-13 del CAP 01):
Helvetica Neue UltraLight, número grande blanco de trazo fino, acento rojo, mucho aire.
❌ Nunca Impact ni Arial Black (rechazadas por Vic el 10-12: *"demasiado vulgares"*).

🔴 ZONAS SEGURAS, medidas el 10-12-2026 sobre el reproductor embebido real (WebKit, iPhone 15 Pro):
el botón de play cae SIEMPRE en el centro (x 40-60 % · y 37-63 %, el 20 % × 26 % de la imagen en
el celular) y no se puede mover. Arriba está el título del video (0-22 %) y abajo el rótulo
«Mirar en YouTube» (78-100 %). Por eso el texto va en el TERCIO IZQUIERDO, entre el 22 % y el
70 % de la altura, y el centro queda vacío. Esto no es gusto: es lo único que se lee.

Uso:
  python3 tools/fondo-miniatura.py --episodio 01 --numero "95%" --frase "no se vende" \
      --salida "_fuentes/FONDO_EP01.png"
"""

from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ANCHO, ALTO = 1280, 720

FUENTE = "/System/Library/Fonts/HelveticaNeue.ttc"
ULTRALIGHT, LIGHT, MEDIUM = 5, 7, 10          # índices dentro del .ttc

PETROLEO = (12, 32, 41)
COBRE = (192, 133, 82)
BLANCO = (255, 255, 255)
ROJO = (255, 77, 94)        # #FF4D5E — contraste 5,4:1 sobre el fondo. El #E31E46 de las
                            # placas del video da 3,2:1 y queda apagado en una miniatura chica.

# Caja segura del texto, en proporción del cuadro (ver el encabezado)
CAJA = (0.06, 0.22, 0.36, 0.70)


def fondo() -> Image.Image:
    """Degradado petróleo + la textura de la cortina del estudio, apenas insinuada + viñeta."""
    y, x = np.mgrid[0:ALTO, 0:ANCHO]
    base = np.zeros((ALTO, ANCHO, 3), dtype=float)
    base[:] = PETROLEO

    # Pliegues verticales de la cortina: suma de senos de distinto período y fase.
    rnd = np.random.default_rng(7)
    pliegues = np.zeros(ANCHO)
    for periodo, amp in ((137, 1.0), (61, 0.55), (29, 0.3), (211, 0.8)):
        pliegues += amp * np.sin(2 * np.pi * (x[0] / periodo) + rnd.uniform(0, 6.28))
    pliegues = pliegues / np.abs(pliegues).max()
    base += (pliegues[None, :, None] * 9)

    # Un poco más de luz arriba a la izquierda, como la luz del set.
    luz = np.exp(-(((x - ANCHO * 0.30) / (ANCHO * 0.75)) ** 2 +
                   ((y - ALTO * 0.28) / (ALTO * 0.85)) ** 2))
    base += luz[..., None] * 16

    # Viñeta: oscurece hacia los bordes.
    r = np.sqrt(((x - ANCHO / 2) / (ANCHO / 2)) ** 2 + ((y - ALTO / 2) / (ALTO / 2)) ** 2)
    base *= (1 - np.clip((r - 0.55) / 0.9, 0, 1) * 0.55)[..., None]

    im = Image.fromarray(base.clip(0, 255).astype("uint8")).filter(ImageFilter.GaussianBlur(1.2))
    # Grano muy leve, para que no se vea plano ni «digital».
    grano = np.asarray(im).astype(float) + rnd.normal(0, 1.6, (ALTO, ANCHO, 3))
    return Image.fromarray(grano.clip(0, 255).astype("uint8")).convert("RGBA")


def fuente(indice: int, tam: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(FUENTE, tam, index=indice)


def ancho_de(d: ImageDraw.ImageDraw, texto: str, f, espaciado: int = 0) -> int:
    if not espaciado:
        return int(d.textlength(texto, font=f))
    return int(sum(d.textlength(c, font=f) for c in texto) + espaciado * (len(texto) - 1))


def escribir(d: ImageDraw.ImageDraw, xy, texto, f, color, espaciado=0):
    if not espaciado:
        d.text(xy, texto, font=f, fill=color)
        return
    x, y = xy
    for c in texto:
        d.text((x, y), c, font=f, fill=color)
        x += d.textlength(c, font=f) + espaciado


def al_ancho(d, texto, indice, objetivo, espaciado_rel=0.0, maximo=320):
    """Busca el cuerpo de letra que hace que el texto mida `objetivo` de ancho."""
    tam = 10
    while tam < maximo:
        f = fuente(indice, tam + 4)
        if ancho_de(d, texto, f, int((tam + 4) * espaciado_rel)) > objetivo:
            break
        tam += 4
    return fuente(indice, tam), int(tam * espaciado_rel)


def componer(episodio: str, numero: str, frase: str, salida: Path) -> Path:
    im = fondo()
    d = ImageDraw.Draw(im)
    x0, y0 = int(CAJA[0] * ANCHO), int(CAJA[1] * ALTO)
    x1, y1 = int(CAJA[2] * ANCHO), int(CAJA[3] * ALTO)
    caja_w = x1 - x0

    rotulo = f"DETRÁS DEL CARTEL · EP {episodio}"
    f_rot, esp_rot = al_ancho(d, rotulo, MEDIUM, caja_w, espaciado_rel=0.30, maximo=40)
    f_num, _ = al_ancho(d, numero, ULTRALIGHT, caja_w)
    f_fra, _ = al_ancho(d, frase, LIGHT, caja_w, maximo=120)

    alto_rot = f_rot.getbbox(rotulo)[3] - f_rot.getbbox(rotulo)[1]
    alto_num = f_num.getbbox(numero)[3] - f_num.getbbox(numero)[1]
    alto_fra = f_fra.getbbox(frase)[3] - f_fra.getbbox(frase)[1]
    hueco1, hueco2 = int(alto_num * 0.22), int(alto_num * 0.16)
    total = alto_rot + hueco1 + alto_num + hueco2 + alto_fra
    y = y0 + max(0, ((y1 - y0) - total) // 2)

    escribir(d, (x0, y), rotulo, f_rot, COBRE, esp_rot)
    y += alto_rot + hueco1
    d.text((x0 - f_num.getbbox(numero)[0], y - f_num.getbbox(numero)[1]), numero, font=f_num, fill=BLANCO)
    y += alto_num + hueco2
    d.text((x0 - f_fra.getbbox(frase)[0], y - f_fra.getbbox(frase)[1]), frase, font=f_fra, fill=ROJO)

    salida = Path(salida)
    salida.parent.mkdir(parents=True, exist_ok=True)
    im.convert("RGB").save(salida)
    print(f"✅ {salida}")
    print(f"   texto dentro de x {CAJA[0]:.0%}-{CAJA[2]:.0%} · y {CAJA[1]:.0%}-{CAJA[3]:.0%}  "
          f"(centro libre para el botón de play)")
    return salida


def main():
    p = argparse.ArgumentParser(description="Fondo con el texto de la miniatura, por código")
    p.add_argument("--episodio", required=True, help="Número de episodio, p. ej. 01")
    p.add_argument("--numero", required=True, help="El dato grande, p. ej. 95%%")
    p.add_argument("--frase", required=True, help="La frase en rojo, p. ej. «no se vende»")
    p.add_argument("--salida", required=True)
    args = p.parse_args()
    componer(args.episodio, args.numero, args.frase, Path(args.salida))


if __name__ == "__main__":
    main()
