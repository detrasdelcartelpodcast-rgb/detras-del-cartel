#!/usr/bin/env python3
"""
Miniatura de un episodio de «Detrás del Cartel» — 1280x720 para YouTube.

Qué hace (0 tokens, todo local):
  1. Saca cuadros candidatos del video del episodio (si se le pasa --video).
  2. Recorta a los conductores con RobustVideoMatting (caja de herramientas).
  3. Los incrusta sobre el DISEÑO hecho en Google Stitch, que ya trae el texto.
     El diseño manda: este programa NO dibuja ni tipografía ni texto.
  4. Pega el emblema arriba a la derecha y deja también una vista chica
     para controlar que se lea en el tamaño real de YouTube.

🔴 El texto de la miniatura NO lo escribe este programa: viene dentro del PNG de
Stitch. Para cambiarlo se vuelve a pedir el diseño a Stitch (ver
_Documentacion/MODULO_EPISODIOS.md, «Miniaturas»). Así el diseño lo hace una
herramienta de diseño y acá solo se compone.

Uso típico:
  python3 tools/miniatura-episodio.py \
      --diseno  ".../Miniaturas/STITCH_SOLO_DISENO.png" \
      --figuras ".../_trabajo/candidatos/t0045.jpg" ".../_trabajo/candidatos/t0200.jpg" \
      --salida  ".../Miniaturas/MINIATURA_CAP01.jpg"

  # Antes, para elegir los cuadros:
  python3 tools/miniatura-episodio.py --video "CAP 01.mp4" --contactos ".../Miniaturas/_trabajo"

Requisitos: el intérprete de la caja de herramientas (trae torch + RVM):
  /Users/victormiascovsky/Antigravity/PROYECTOS_APPS/inmovalue-caja-herramientas/.venv/bin/python
"""

from __future__ import annotations

import argparse
import os
import subprocess
import sys
from pathlib import Path

CAJA = Path("/Users/victormiascovsky/Antigravity/PROYECTOS_APPS/inmovalue-caja-herramientas")
VENV_PYTHON = CAJA / ".venv" / "bin" / "python"
if VENV_PYTHON.exists() and sys.executable != str(VENV_PYTHON):
    try:
        import torch  # noqa: F401
    except ImportError:
        os.execv(str(VENV_PYTHON), [str(VENV_PYTHON)] + sys.argv)

import cv2
import numpy as np
import torch
from PIL import Image

ANCHO, ALTO = 1280, 720
EMBLEMA_POR_DEFECTO = Path(
    "/Users/victormiascovsky/Library/Mobile Documents/com~apple~CloudDocs/"
    "Personales/Detras del cartel/Miniaturas/EMBLEMA.webp"
)
# Segundos del video de los que se saca un cuadro candidato.
SEGUNDOS_CANDIDATOS = (8, 45, 120, 200, 320, 450, 600, 780, 900, 1050, 1200, 1300)


# ---------------------------------------------------------------- candidatos
def sacar_candidatos(video: Path, destino: Path) -> list[Path]:
    """Un cuadro por cada segundo de SEGUNDOS_CANDIDATOS + una hoja de contactos."""
    carpeta = destino / "candidatos"
    carpeta.mkdir(parents=True, exist_ok=True)
    sacados: list[Path] = []
    for seg in SEGUNDOS_CANDIDATOS:
        destino_jpg = carpeta / f"t{seg:04d}.jpg"
        r = subprocess.run(
            ["ffmpeg", "-y", "-ss", str(seg), "-i", str(video), "-frames:v", "1",
             "-q:v", "2", str(destino_jpg)],
            capture_output=True,
        )
        if r.returncode == 0 and destino_jpg.exists():
            sacados.append(destino_jpg)
    if sacados:
        filas, cols = 3, 4
        miniatura_w = 480
        hoja = Image.new("RGB", (cols * miniatura_w, filas * (miniatura_w * 9 // 16)), (0, 0, 0))
        for i, ruta in enumerate(sacados[: filas * cols]):
            im = Image.open(ruta).resize((miniatura_w, miniatura_w * 9 // 16), Image.LANCZOS)
            hoja.paste(im, ((i % cols) * miniatura_w, (i // cols) * (miniatura_w * 9 // 16)))
        hoja.save(destino / "CONTACTOS.jpg", quality=88)
    return sacados


# ----------------------------------------------------------------- recortes
def recortar_persona(ruta: Path, modelo, device, calidad: float = 0.4) -> Image.Image:
    bgr = cv2.imread(str(ruta))
    if bgr is None:
        raise SystemExit(f"❌ No se pudo abrir: {ruta}")
    rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
    src = torch.from_numpy(rgb).permute(2, 0, 1).unsqueeze(0).float().div(255.0).to(device)
    with torch.no_grad():
        _fgr, pha, *_ = modelo(src, downsample_ratio=calidad)
    alpha = (pha[0, 0].cpu().numpy() * 255).astype("uint8")
    return Image.fromarray(np.dstack([rgb, alpha]), "RGBA")


def encuadrar(figura: Image.Image, alto_destino: int) -> Image.Image:
    """Recorta a cabeza + torso, centrado en la cabeza, y escala."""
    alpha = np.asarray(figura.split()[3])
    ys, xs = np.where(alpha > 30)
    if not len(xs):
        raise SystemExit("❌ No se detectó ninguna persona en el cuadro")
    arriba = int(ys.min())
    cx = int(xs[ys < arriba + 70].mean())
    caja = (max(0, cx - 310), max(0, arriba - 45),
            min(figura.width, cx + 310), min(figura.height, arriba + 625))
    recorte = figura.crop(caja)
    escala = alto_destino / recorte.height
    return recorte.resize((int(recorte.width * escala), alto_destino), Image.LANCZOS)


def desvanecer_borde(fig: Image.Image, lado: str, ancho: int = 120) -> Image.Image:
    """
    🔴 El encuadre corta el cuerpo con una línea vertical recta, y eso es exactamente lo que se
    lee como «foto pegada». Se disuelve ese borde en degradado para que la figura se funda con
    el fondo en vez de terminar en un filo.
    `lado` es el borde que mira al centro de la miniatura: 'derecha' o 'izquierda'.
    """
    alpha = np.asarray(fig.split()[3]).astype(float)
    rampa = np.ones(fig.width)
    tramo = np.linspace(1.0, 0.0, min(ancho, fig.width))
    if lado == "derecha":
        rampa[-len(tramo):] = tramo
    else:
        rampa[:len(tramo)] = tramo[::-1]
    nuevo = (alpha * rampa[None, :]).clip(0, 255).astype("uint8")
    fig = fig.copy()
    fig.putalpha(Image.fromarray(nuevo))
    return fig


# ---------------------------------------------------------------- composición
def componer(diseno: Path, figuras: list[Path], salida: Path, emblema: Path | None,
             desde_x: int = 560, reparto: str = "costados", alto_figura: int = 570) -> Path:
    """
    reparto='costados' (recomendado): el diseño trae el texto CENTRADO y las personas van
        una a cada lado, sangrando por los bordes. Es el que mejor se lee a 360 px.
    reparto='derecha': el diseño trae el texto a la izquierda y las personas se apilan
        a la derecha desde `desde_x`.
    """
    device = "mps" if torch.backends.mps.is_available() else "cpu"
    print(f"🚀 RobustVideoMatting en {device.upper()}…")
    modelo = torch.hub.load("PeterL1n/RobustVideoMatting", "mobilenetv3", verbose=False)
    modelo = modelo.to(device).eval()

    base = Image.open(diseno).convert("RGBA").resize((ANCHO, ALTO), Image.LANCZOS)

    if reparto == "derecha":
        # Velo oscuro que entra desde desde_x: despega a las personas del fondo del diseño.
        velo = np.zeros((ALTO, ANCHO), dtype=np.uint8)
        for x in range(ANCHO):
            velo[:, x] = int(np.clip((x - desde_x) / 300 * 90, 0, 90))
        base = Image.composite(Image.new("RGBA", (ANCHO, ALTO), (0, 0, 0, 255)),
                               base, Image.fromarray(velo))

    recortadas = [encuadrar(recortar_persona(Path(r), modelo, device), alto_figura
                            if reparto == "costados" else a)
                  for r, a in zip(figuras, ([alto_figura] * len(figuras)) if reparto == "costados"
                                  else ([500, 560] if len(figuras) == 2 else [520] * len(figuras)))]

    if reparto == "costados":
        # Primera a la izquierda sangrando por el borde, última a la derecha ídem.
        if len(recortadas) > 1:
            equis = [-55, ANCHO - recortadas[-1].width + 70]
            recortadas[0] = desvanecer_borde(recortadas[0], "derecha")
            recortadas[-1] = desvanecer_borde(recortadas[-1], "izquierda")
        else:
            equis = [ANCHO - recortadas[0].width + 70]
            recortadas[0] = desvanecer_borde(recortadas[0], "izquierda")
    elif len(recortadas) == 2:
        # El último sangra por el borde derecho; el primero se apoya atrás con un solape corto,
        # para que las dos cabezas se vean enteras y no se amontonen.
        SOLAPE = 110
        x2 = ANCHO - recortadas[-1].width + 60
        equis = [max(desde_x, x2 - recortadas[0].width + SOLAPE), x2]
    else:
        equis = [desde_x + 120]

    capa = Image.new("RGBA", (ANCHO, ALTO), (0, 0, 0, 0))
    for ruta, fig, x in zip(figuras, recortadas, equis):
        capa.alpha_composite(fig, (x, ALTO - fig.height))
        print(f"  • {Path(ruta).name} → {fig.width}x{fig.height} en x={x}")
    base.alpha_composite(capa)

    # 🔴 El emblema NO va en la miniatura (verificado el 10-12: a 360 px es una mancha y YouTube
    # ya muestra el avatar del canal). Solo se pega si se pide con --emblema.
    if emblema and Path(emblema).exists():
        logo = Image.open(emblema).convert("RGBA")
        logo.thumbnail((118, 118), Image.LANCZOS)
        base.alpha_composite(logo, (ANCHO - logo.width - 26, 20))

    salida = Path(salida)
    salida.parent.mkdir(parents=True, exist_ok=True)
    final = base.convert("RGB")
    final.save(salida, quality=94)

    # Vista de control: grande + como se ve de verdad en YouTube (360 px).
    hoja = Image.new("RGB", (900, 700), (18, 18, 18))
    hoja.paste(final.resize((860, 484), Image.LANCZOS), (20, 20))
    hoja.paste(final.resize((360, 203), Image.LANCZOS), (270, 530))
    vista = salida.with_name(salida.stem + "_VISTA.jpg")
    hoja.save(vista, quality=92)
    print(f"✅ {salida}\n👁️  {vista}")
    return salida


def main():
    p = argparse.ArgumentParser(description="Miniatura 1280x720 de un episodio del podcast")
    p.add_argument("--video", help="Video del episodio: saca cuadros candidatos y termina")
    p.add_argument("--contactos", help="Carpeta donde dejar los candidatos y la hoja de contactos")
    p.add_argument("--diseno", help="PNG del diseño hecho en Stitch (trae el texto)")
    p.add_argument("--figuras", nargs="+", help="Cuadros de los conductores (el último va adelante)")
    p.add_argument("--salida", help="JPG de salida")
    p.add_argument("--emblema", default=None,
                   help="Logo. Por defecto NO se pone: a 360 px no se lee y YouTube ya muestra "
                        "el avatar del canal. Pasar una ruta solo si se quiere igual.")
    p.add_argument("--reparto", default="costados", choices=["costados", "derecha"],
                   help="costados: texto centrado y una persona de cada lado (default). "
                        "derecha: texto a la izquierda y las personas apiladas a la derecha.")
    p.add_argument("--alto-figura", type=int, default=570,
                   help="Alto de cada persona en píxeles, con reparto=costados (default 570 de 720)")
    p.add_argument("--desde-x", type=int, default=560,
                   help="Con reparto=derecha: dónde arranca la zona de las personas")
    args = p.parse_args()

    if args.video:
        destino = Path(args.contactos or Path(args.video).parent)
        sacados = sacar_candidatos(Path(args.video), destino)
        print(f"✅ {len(sacados)} candidatos en {destino / 'candidatos'}")
        print(f"👁️  Hoja de contactos: {destino / 'CONTACTOS.jpg'}")
        return

    if not (args.diseno and args.figuras and args.salida):
        p.error("hacen falta --diseno, --figuras y --salida (o --video para sacar candidatos)")
    componer(Path(args.diseno), args.figuras, Path(args.salida),
             Path(args.emblema) if args.emblema else None,
             args.desde_x, args.reparto, args.alto_figura)


if __name__ == "__main__":
    main()
