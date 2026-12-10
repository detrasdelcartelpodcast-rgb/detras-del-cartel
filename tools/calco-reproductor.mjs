/* ==========================================================================
   CALCO DEL REPRODUCTOR DE YOUTUBE — para saber qué tapa, medido, no estimado.

   Qué hace: abre un reproductor embebido de YouTube de verdad, **le sirve NUESTRA miniatura
   como póster** (intercepta la imagen que el reproductor pide a i.ytimg.com) y lo fotografía.
   Después, la diferencia entre esa foto y la miniatura original es exactamente el «calco»:
   el botón de play, el título del video, el avatar y el rótulo «Mirar en YouTube».

   Para qué: `tools/prueba-miniatura.py` pega ese calco encima de cualquier miniatura nueva y
   muestra qué queda tapado. Así ninguna miniatura se aprueba sin ver el caso real.

   🔴 Rehacerlo SOLO si YouTube cambia el reproductor. Los calcos vigentes son del 10-12-2026
   y viven en `Miniaturas/_fuentes/CALCO_REPRODUCTOR_*.png`.

   Medidas tomadas el 10-12-2026 (WebKit, el motor del iPhone):
     · reproductor en el celular (iPhone 15 Pro):  327 x 184 pt
     · reproductor en escritorio (main max-w-4xl): 830 x 467 px
     · el botón de play cae SIEMPRE en el centro: x 40-60 % / y 37-63 % en el celular

   Cómo correrlo (playwright vive en otra app del ecosistema; no se duplica acá):
     cd ../inmovalue-contenido-app
     PLAYWRIGHT_BROWSERS_PATH=~/InmovalueHerramientas/ms-playwright \
       node ../detras-del-cartel/tools/calco-reproductor.mjs <miniatura.jpg> <carpeta de salida>

   Hace falta servir el HTML desde un origen http (YouTube rechaza el embed desde about:blank
   con «Error 153»): el propio programa levanta un servidor en el puerto 8777.
========================================================================== */
import { webkit } from 'playwright'
import { createServer } from 'node:http'
import fs from 'node:fs'
import path from 'node:path'

const MINIATURA = process.argv[2]
const SALIDA = process.argv[3]
if (!MINIATURA || !SALIDA) {
  console.error('uso: node calco-reproductor.mjs <miniatura.jpg> <carpeta de salida>')
  process.exit(1)
}
const poster = fs.readFileSync(MINIATURA)

// Un video público cualquiera: sólo se usa para que YouTube dibuje su reproductor.
const VIDEO = 'Cz5MH_V0ntw'
const PUERTO = 8777

const pagina = (ancho) => `<!doctype html><html><head>
<meta name="viewport" content="width=device-width,initial-scale=1"></head>
<body style="margin:0;background:#07090E">
<div style="${ancho ? `max-width:${ancho}px;margin:0 auto;padding:0 32px` : 'padding:0 16px'}">
  <div style="background:#0e1320;border:1px solid rgba(245,158,11,.2);border-radius:24px;padding:${ancho ? 32 : 16}px">
    <div style="font:700 10px ui-monospace;color:#f59e0b;letter-spacing:.15em;padding:0 4px 12px">ULTIMO EPISODIO</div>
    <div id="caja" style="aspect-ratio:16/9;border-radius:16px;overflow:hidden;background:#000">
      <iframe style="width:100%;height:100%;border:0" src="https://www.youtube-nocookie.com/embed/${VIDEO}?rel=0" allow="encrypted-media"></iframe>
    </div>
  </div>
</div></body></html>`

const servidor = createServer((req, res) => {
  res.writeHead(200, { 'Content-Type': 'text/html; charset=utf-8' })
  res.end(pagina(req.url.includes('escritorio') ? 896 : 0))
}).listen(PUERTO)

const navegador = await webkit.launch()

for (const [nombre, ruta, contexto] of [
  ['CALCO_REPRODUCTOR_CELULAR.png', '/', { viewport: { width: 393, height: 659 }, deviceScaleFactor: 3, isMobile: true, hasTouch: true }],
  ['CALCO_REPRODUCTOR_ESCRITORIO.png', '/escritorio', { viewport: { width: 1440, height: 900 }, deviceScaleFactor: 2 }],
]) {
  const p = await (await navegador.newContext(contexto)).newPage()
  await p.route(/i\d?\.ytimg\.com\/vi\//, (r) =>
    r.fulfill({ status: 200, contentType: 'image/jpeg', body: poster }))
  await p.goto(`http://localhost:${PUERTO}${ruta}`, { waitUntil: 'load' })
  await p.waitForTimeout(9000)
  const caja = await p.locator('#caja').boundingBox()
  const destino = path.join(SALIDA, nombre.replace('.png', '_CRUDO.png'))
  await p.locator('#caja').screenshot({ path: destino })
  console.log(`✅ ${destino}  ·  reproductor de ${Math.round(caja.width)} x ${Math.round(caja.height)}`)
}

await navegador.close()
servidor.close()
console.log('\n🔴 Falta el último paso: restar la miniatura original a cada captura para')
console.log('   quedarse sólo con lo que dibuja YouTube. Lo hace `tools/calco-restar.py`.')
