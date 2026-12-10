import { randomUUID } from 'node:crypto'
import { spawn } from 'node:child_process'
import { readdir, readFile, stat, writeFile, mkdir } from 'node:fs/promises'
import path from 'node:path'

/* ==========================================================================
   MÓDULO DE EPISODIOS — SOLO EN DESARROLLO (localhost)

   Pedido de Vic (10-12-2026): *"cómo vamos a automatizar esto adentro de la aplicación…
   porque mañana se cierra este chat y pierdo todo el conocimiento"*.

   Qué hace: mira la carpeta de episodios en iCloud y dice, por cada capítulo, qué falta;
   y deja correr con un botón las herramientas que ya existen (transcribir, miniatura,
   borrador de publicación). El trabajo pesado lo hacen los programas de `tools/`: acá no
   se duplica nada.

   🔴 SIN TOPE DE CANTIDAD. Vic (10-12): *"no definí una cantidad, así que debería ser
   ilimitada"*. Se lee la carpeta; si mañana hay 40 capítulos, salen 40.

   CANDADOS — son los mismos que los del botón de publicar, por el mismo motivo: esto
   ejecuta programas de la máquina y no puede quedar abierto en internet.
     0. En producción devuelve 404.
     1. Token generado al arrancar el servidor, que vive sólo en memoria y viaja en una
        cabecera propia (obliga al preflight desde cualquier otro sitio).
     2. Si viene `Origin`, tiene que ser localhost/127.0.0.1.
     3. El nombre del servidor tiene que ser uno de los de casa.
     4. 🔴 Sólo se ejecutan los programas de la lista blanca de abajo, con argumentos
        armados acá. Nunca llega un comando desde el navegador.
========================================================================== */

const EN_PRODUCCION = process.env.NODE_ENV === 'production'
const TOKEN = randomUUID()
const RAIZ = process.cwd()

const BASE = '/Users/victormiascovsky/Library/Mobile Documents/com~apple~CloudDocs/Personales/Detras del cartel'
const EPISODIOS = path.join(BASE, 'Episodios')
const MATERIAL = path.join(EPISODIOS, '_material')
const MINIATURAS = path.join(BASE, 'Miniaturas')
const FUENTES = path.join(MINIATURAS, '_fuentes')
const GRABACION = path.join(BASE, 'Grabacion')

// El intérprete de la caja de herramientas: es el único que tiene torch + MPS (recorte de
// personas) y mlx-whisper (transcripción). El `python3` del sistema no sirve.
const PYTHON = '/Users/victormiascovsky/Antigravity/PROYECTOS_APPS/inmovalue-caja-herramientas/.venv/bin/python'

const json = (datos, estado = 200) => Response.json(datos, { status: estado })
const noExiste = () => new Response('Not Found', { status: 404 })

const NOMBRES_PERMITIDOS =
  /^(localhost|127\.0\.0\.1|\[::1\]|macbook-pro-de-victor(\.tail460b3a\.ts\.net)?)(:\d+)?$/

const nombreConfiable = (request) =>
  NOMBRES_PERMITIDOS.test(request.headers.get('host') || '')

function permitido(request) {
  if (!nombreConfiable(request)) return false
  if (request.headers.get('x-episodios-token') !== TOKEN) return false
  const origen = request.headers.get('origin')
  if (origen && !/^http:\/\/(localhost|127\.0\.0\.1)(:\d+)?$/.test(origen)) return false
  return true
}

/* ---------------------------------------------------------------- utilidades */

const existe = (p) => stat(p).then(() => true, () => false)

async function tamaño(p) {
  try { return (await stat(p)).size } catch { return 0 }
}

/** «DETRAS DEL CARTEL - CAP 01 - V1.mp4» → { nombre: 'DETRAS DEL CARTEL - CAP 01', numero: '01' } */
function identificar(archivo) {
  const nombre = archivo.replace(/\.[^.]+$/, '').replace(/\s*-\s*V\d+$/i, '')
  const m = nombre.match(/CAP\s*0*(\d+)/i)
  return { nombre, numero: m ? String(m[1]).padStart(2, '0') : null }
}

/** Minutos del último tramo de la transcripción = duración aproximada del episodio. */
async function duracionDesdeTranscripcion(carpeta) {
  try {
    const txt = await readFile(path.join(carpeta, 'transcripcion.txt'), 'utf8')
    const tiempos = [...txt.matchAll(/(\d{1,2}):(\d{2})(?::(\d{2}))?/g)]
    if (!tiempos.length) return null
    const u = tiempos[tiempos.length - 1]
    const seg = u[3] ? Number(u[1]) * 3600 + Number(u[2]) * 60 + Number(u[3])
                     : Number(u[1]) * 60 + Number(u[2])
    return seg
  } catch { return null }
}

async function listarEpisodios() {
  if (!(await existe(EPISODIOS))) return []
  const archivos = (await readdir(EPISODIOS))
    .filter((f) => /\.(mp4|mov|m4v)$/i.test(f) && !f.startsWith('.'))
    .sort()

  const salida = []
  for (const archivo of archivos) {
    const { nombre, numero } = identificar(archivo)
    const carpeta = path.join(MATERIAL, nombre)
    const miniatura = path.join(MINIATURAS, `MINIATURA_CAP${numero || '00'}.jpg`)
    const publicacion = path.join(carpeta, 'publicacion.json')

    let datosPublicacion = null
    try { datosPublicacion = JSON.parse(await readFile(publicacion, 'utf8')) } catch {}

    salida.push({
      numero,
      nombre,
      archivo,
      ruta: path.join(EPISODIOS, archivo),
      pesoMB: Math.round((await tamaño(path.join(EPISODIOS, archivo))) / 1048576),
      duracionSeg: await duracionDesdeTranscripcion(carpeta),
      pasos: {
        transcripcion: await existe(path.join(carpeta, 'transcripcion.txt')),
        subtitulos: await existe(path.join(carpeta, 'subtitulos.srt')),
        miniatura: await existe(miniatura),
        miniaturaProbada: await existe(miniatura.replace(/\.jpg$/, '_PRUEBA.jpg')),
        publicacion: Boolean(datosPublicacion),
      },
      rutas: { carpeta, miniatura, publicacion },
      titulo: datosPublicacion?.titulo || null,
    })
  }
  return salida
}

/** Qué episodios ya están en el canal (se cruza con el feed público). */
async function publicadosEnYoutube() {
  try {
    const { obtenerEpisodios } = await import('../../../../lib/youtube.js')
    const d = await obtenerEpisodios()
    return (d?.episodios || []).map((e) => ({ id: e.id, titulo: e.titulo, fecha: e.fecha }))
  } catch { return [] }
}

/* ------------------------------------------------------------------- tareas

   Una tarea = un programa de `tools/` corriendo. Se guardan en memoria con su salida,
   para que la pantalla pueda mostrar el avance sin quedarse colgada esperando.
   Transcribir un capítulo de una hora tarda varios minutos: no puede ser un pedido que
   espera la respuesta. */

const tareas = new Map()

// 🔴 Lista blanca. Lo único que se puede ejecutar. Los argumentos se arman acá, nunca
// llegan del navegador: del navegador sólo viene QUÉ episodio y QUÉ acción.
const PROGRAMAS = {
  transcribir: (ep) => [path.join(RAIZ, 'tools/transcribir-episodio.py'), ep.ruta],
  miniatura: (ep, opciones) => [
    path.join(RAIZ, 'tools/miniatura-episodio.py'),
    '--diseno', path.join(FUENTES, `FONDO_EP${ep.numero}.png`),
    '--figuras', path.join(FUENTES, 'FOTOGRAMA_VICTOR.jpg'), path.join(FUENTES, 'FOTOGRAMA_DANIEL.jpg'),
    '--salida', ep.rutas.miniatura,
    '--reparto', 'derecha', '--desde-x', '470',
  ],
  fondo: (ep, opciones) => [
    path.join(RAIZ, 'tools/fondo-miniatura.py'),
    '--episodio', ep.numero,
    '--numero', String(opciones?.numero || '').slice(0, 12),
    '--frase', String(opciones?.frase || '').slice(0, 40),
    '--salida', path.join(FUENTES, `FONDO_EP${ep.numero}.png`),
  ],
  probar: (ep) => [path.join(RAIZ, 'tools/prueba-miniatura.py'), '--miniatura', ep.rutas.miniatura],
}

function lanzar(accion, ep, opciones) {
  const id = randomUUID()
  const args = PROGRAMAS[accion](ep, opciones)
  const tarea = { id, accion, episodio: ep.nombre, estado: 'corriendo', lineas: [], desde: Date.now() }
  tareas.set(id, tarea)

  const hijo = spawn(PYTHON, args, { cwd: RAIZ })
  const guardar = (b) => {
    const texto = String(b).split('\n').filter((l) => l.trim() && !/warning/i.test(l))
    tarea.lineas.push(...texto)
    if (tarea.lineas.length > 300) tarea.lineas.splice(0, tarea.lineas.length - 300)
  }
  hijo.stdout.on('data', guardar)
  hijo.stderr.on('data', guardar)
  hijo.on('close', (codigo) => {
    tarea.estado = codigo === 0 ? 'listo' : 'error'
    tarea.codigo = codigo
    tarea.segundos = Math.round((Date.now() - tarea.desde) / 1000)
  })
  hijo.on('error', (e) => { tarea.estado = 'error'; tarea.lineas.push(e.message) })
  return tarea
}

/* ------------------------------------------------- borrador de publicación

   Arma título, descripción y capítulos SIN inventar nada: los capítulos salen de los
   minutos reales de la transcripción, agrupando los tramos en bloques. Es un borrador
   para corregir, no un texto final: lo que se publica lo aprueba Vic. */

async function borradorPublicacion(ep) {
  const transcripcion = await readFile(path.join(ep.rutas.carpeta, 'transcripcion.txt'), 'utf8')
  const tramos = [...transcripcion.matchAll(/\[?(\d{1,2}):(\d{2})(?::(\d{2}))?\]?\s*(.+)/g)]
    .map((m) => ({
      seg: m[3] ? Number(m[1]) * 3600 + Number(m[2]) * 60 + Number(m[3])
                : Number(m[1]) * 60 + Number(m[2]),
      texto: m[4].trim(),
    }))
    .filter((t) => t.texto.length > 3)

  // Un capítulo cada ~4 minutos, cortando en el tramo más cercano. YouTube pide que el
  // primero empiece en 0:00 y que haya al menos tres.
  const PASO = 240
  const capitulos = []
  let proximo = 0
  for (const t of tramos) {
    if (t.seg >= proximo) {
      capitulos.push({ seg: capitulos.length === 0 ? 0 : t.seg, titulo: t.texto.slice(0, 70) })
      proximo = t.seg + PASO
    }
  }

  const hhmmss = (s) => {
    const h = Math.floor(s / 3600), m = Math.floor((s % 3600) / 60), g = s % 60
    return h ? `${h}:${String(m).padStart(2, '0')}:${String(g).padStart(2, '0')}`
             : `${m}:${String(g).padStart(2, '0')}`
  }

  const datos = {
    episodio: ep.numero,
    titulo: `#${Number(ep.numero)} · ${'(poner el título)'} | Detrás del Cartel`,
    descripcion: [
      '(dos o tres líneas sobre el episodio: lo primero que se lee en YouTube y lo que citan los buscadores)',
      '',
      'Detrás del Cartel — el lado B del mercado inmobiliario.',
      'Con Daniel Bryn y Víctor Miascovsky.',
      '',
      'Escuchalo también en Spotify y en Apple Podcasts.',
      'https://detrasdelcartel.com',
      '',
      'CAPÍTULOS',
    ].join('\n'),
    capitulos: capitulos.map((c) => ({ tiempo: hhmmss(c.seg), titulo: c.titulo })),
    etiquetas: ['podcast inmobiliario', 'mercado inmobiliario', 'Buenos Aires', 'vender propiedad',
                'CABA', 'zona norte', 'Detrás del Cartel'],
    revisado: false,
    generado: new Date().toISOString(),
    aviso: 'BORRADOR automático. Los títulos de los capítulos son el texto que se dijo en ese minuto: hay que redactarlos. Nada se publica sin el OK de Vic.',
  }
  await mkdir(ep.rutas.carpeta, { recursive: true })
  await writeFile(ep.rutas.publicacion, JSON.stringify(datos, null, 2))
  return datos
}

/* --------------------------------------------------------------------- rutas */

export async function GET(request, { params }) {
  if (EN_PRODUCCION) return noExiste()
  const { accion } = await params

  if (accion === 'token') {
    if (!nombreConfiable(request)) return json({ ok: false, error: 'sin permiso' }, 403)
    return json({ ok: true, token: TOKEN })
  }

  if (!permitido(request)) return json({ ok: false, error: 'sin permiso' }, 403)

  if (accion === 'estado') {
    const [episodios, publicados] = await Promise.all([listarEpisodios(), publicadosEnYoutube()])
    return json({ ok: true, episodios, publicados, carpetas: { EPISODIOS, MINIATURAS, GRABACION } })
  }

  if (accion === 'tareas') {
    return json({ ok: true, tareas: [...tareas.values()].slice(-12) })
  }

  return noExiste()
}

export async function POST(request, { params }) {
  if (EN_PRODUCCION) return noExiste()
  const { accion } = await params
  if (!permitido(request)) return json({ ok: false, error: 'sin permiso' }, 403)

  let cuerpo = {}
  try { cuerpo = await request.json() } catch {}

  const episodios = await listarEpisodios()
  const ep = episodios.find((e) => e.nombre === cuerpo.episodio)
  if (!ep) return json({ ok: false, error: 'ese episodio no está en la carpeta' }, 400)

  if (accion === 'publicacion') {
    if (!ep.pasos.transcripcion) {
      return json({ ok: false, error: 'primero hay que transcribir: los capítulos salen de los minutos reales' }, 400)
    }
    try {
      return json({ ok: true, datos: await borradorPublicacion(ep) })
    } catch (e) {
      return json({ ok: false, error: e.message }, 500)
    }
  }

  if (!PROGRAMAS[accion]) return noExiste()

  if (accion === 'miniatura' && !(await existe(path.join(FUENTES, `FONDO_EP${ep.numero}.png`)))) {
    return json({ ok: false, error: `falta el fondo: generalo primero (FONDO_EP${ep.numero}.png)` }, 400)
  }

  return json({ ok: true, tarea: lanzar(accion, ep, cuerpo) })
}

export const dynamic = 'force-dynamic'
