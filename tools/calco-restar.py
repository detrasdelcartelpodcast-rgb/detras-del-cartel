#!/usr/bin/env python3
"""
Segundo paso del calco: le resta la miniatura original a la captura del reproductor, y lo que
queda —el botón de play, el título, el avatar y el rótulo «Mirar en YouTube»— se guarda como
PNG con transparencia. Ese es el calco que `prueba-miniatura.py` pega sobre cualquier miniatura.

Uso:  python3 tools/calco-restar.py --miniatura <la misma que se usó de póster> --carpeta <_fuentes>
"""
from __future__ import annotations
import argparse
from pathlib import Path
import numpy as np
from PIL import Image

p = argparse.ArgumentParser()
p.add_argument('--miniatura', required=True)
p.add_argument('--carpeta', required=True)
a = p.parse_args()

original = Image.open(a.miniatura).convert('RGB')
carpeta = Path(a.carpeta)
for crudo in sorted(carpeta.glob('CALCO_REPRODUCTOR_*_CRUDO.png')):
    cap = Image.open(crudo).convert('RGB')
    base = original.resize(cap.size, Image.LANCZOS)
    dif = np.abs(np.asarray(cap).astype(int) - np.asarray(base).astype(int)).sum(axis=2)
    alpha = np.clip((dif - 25) * 3, 0, 255).astype('uint8')
    destino = carpeta / crudo.name.replace('_CRUDO', '')
    Image.fromarray(np.dstack([np.asarray(cap), alpha])).save(destino)
    crudo.unlink()
    print(f'✅ {destino.name}  ·  YouTube tapa el {(alpha > 120).mean() * 100:.1f}% de la imagen')
