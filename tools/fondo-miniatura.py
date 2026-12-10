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

from PIL import ImageDraw

import sys
sys.path.insert(0, str(Path(__file__).parent))
from marca import BLANCO, COBRE, ROJO, ULTRALIGHT, LIGHT, MEDIUM      # noqa: E402
from marca import al_ancho, escribir, lienzo                          # noqa: E402

ANCHO, ALTO = 1280, 720

CAJA = (0.06, 0.22, 0.36, 0.70)


def componer(episodio: str, numero: str, frase: str, salida: Path) -> Path:
    im = lienzo(ANCHO, ALTO)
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
