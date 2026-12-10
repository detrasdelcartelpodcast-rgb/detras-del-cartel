"""
El estilo de «Detrás del Cartel», en un solo lugar.

Colores, tipografía y el lienzo del estudio. Lo usan `fondo-miniatura.py` (la rectangular de
YouTube) y `portada-episodio.py` (la cuadrada de Spotify y Apple), para que las dos salgan del
mismo sitio y no se vayan separando con el tiempo.

El estilo sale de las placas gráficas del propio video (segundos 5-13 del CAP 01): Helvetica
Neue UltraLight, número grande blanco de trazo fino, acento rojo, mucho aire.
❌ Nunca Impact ni Arial Black (rechazadas por Vic el 10-12-2026: *"demasiado vulgares"*).
"""

from __future__ import annotations

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

FUENTE = "/System/Library/Fonts/HelveticaNeue.ttc"
ULTRALIGHT, LIGHT, MEDIUM = 5, 7, 10          # índices dentro del .ttc

PETROLEO = (12, 32, 41)
COBRE = (192, 133, 82)
BLANCO = (255, 255, 255)
ROJO = (255, 77, 94)        # #FF4D5E — contraste 5,4:1 sobre el fondo. El #E31E46 de las
                            # placas del video da 3,2:1 y queda apagado en una imagen chica.


def lienzo(ancho: int, alto: int, semilla: int = 7) -> Image.Image:
    """
    El fondo del estudio: degradado petróleo + la textura de la cortina apenas insinuada,
    la luz del set arriba a la izquierda, viñeta y un grano muy leve para que no se vea
    plano ni «digital».

    Se dibuja chico y se agranda a propósito: es todo de frecuencia baja (manchas suaves),
    así que no pierde nada y evita trabajar con matrices enormes. El grano sí va al tamaño
    final, porque si se agranda deja de ser grano y se convierte en manchas.
    """
    ESCALA = max(1, min(ancho, alto) // 720)
    w, h = ancho // ESCALA, alto // ESCALA
    y, x = np.mgrid[0:h, 0:w]
    base = np.zeros((h, w, 3), dtype=float)
    base[:] = PETROLEO

    # Pliegues verticales de la cortina: suma de senos de distinto período y fase.
    rnd = np.random.default_rng(semilla)
    pliegues = np.zeros(w)
    for periodo, amp in ((137, 1.0), (61, 0.55), (29, 0.3), (211, 0.8)):
        pliegues += amp * np.sin(2 * np.pi * (x[0] / (periodo * w / 1280)) + rnd.uniform(0, 6.28))
    pliegues = pliegues / np.abs(pliegues).max()
    base += (pliegues[None, :, None] * 9)

    # Un poco más de luz arriba a la izquierda, como la luz del set.
    luz = np.exp(-(((x - w * 0.30) / (w * 0.75)) ** 2 + ((y - h * 0.28) / (h * 0.85)) ** 2))
    base += luz[..., None] * 16

    # Viñeta: oscurece hacia los bordes.
    r = np.sqrt(((x - w / 2) / (w / 2)) ** 2 + ((y - h / 2) / (h / 2)) ** 2)
    base *= (1 - np.clip((r - 0.55) / 0.9, 0, 1) * 0.55)[..., None]

    im = Image.fromarray(base.clip(0, 255).astype("uint8")).filter(ImageFilter.GaussianBlur(1.2))
    if (w, h) != (ancho, alto):
        im = im.resize((ancho, alto), Image.LANCZOS)

    grano = np.asarray(im).astype(np.int16) + rnd.normal(0, 1.6, (alto, ancho, 3)).astype(np.int16)
    return Image.fromarray(grano.clip(0, 255).astype("uint8")).convert("RGBA")


def fuente(indice: int, tam: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(FUENTE, tam, index=indice)


def ancho_de(d: ImageDraw.ImageDraw, texto: str, f, espaciado: int = 0) -> int:
    if not espaciado:
        return int(d.textlength(texto, font=f))
    return int(sum(d.textlength(c, font=f) for c in texto) + espaciado * (len(texto) - 1))


def escribir(d: ImageDraw.ImageDraw, xy, texto, f, color, espaciado=0):
    """Escribe con separación extra entre letras (la tipografía no la trae)."""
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


def alto_de(f, texto: str) -> int:
    caja = f.getbbox(texto)
    return caja[3] - caja[1]


def pegar_texto(d, x, y, texto, f, color):
    """Dibuja con la esquina de la TINTA en (x, y), no la del renglón."""
    caja = f.getbbox(texto)
    d.text((x - caja[0], y - caja[1]), texto, font=f, fill=color)
