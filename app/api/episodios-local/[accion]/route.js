import { randomUUID } from 'node:crypto'
import { spawn } from 'node:child_process'
import { readdir, readFile, stat } from 'node:fs/promises'
import path from 'node:path'
import { pruebaVigente } from '../../../../lib/episodios.js'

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

/** Cuándo se escribió el archivo (en milisegundos). 0 si no está. */
async function cuando(p) {
  try { return (await stat(p)).mtimeMs } catch { return 0 }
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

    // Las imágenes de un episodio. `imagenes` dice cuáles se pueden mirar en la pantalla;
    // el navegador las pide por `GET imagen?episodio=…&cual=…`.
    // 🔴 Son DOS formatos distintos, no uno recortado: la rectangular es de YouTube y la
    // cuadrada es de Spotify y Apple.
    const vista = miniatura.replace(/\.jpg$/, '_VISTA.jpg')
    const prueba = miniatura.replace(/\.jpg$/, '_PRUEBA.jpg')
    const portada = path.join(MINIATURAS, `PORTADA_CAP${numero || '00'}.jpg`)
    const portadaVista = portada.replace(/\.jpg$/, '_VISTA.jpg')
    const [cuandoMiniatura, cuandoVista, cuandoPrueba, cuandoPortada, cuandoPortadaVista] =
      await Promise.all([miniatura, vista, prueba, portada, portadaVista].map(cuando))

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
        miniatura: cuandoMiniatura > 0,
        miniaturaProbada: pruebaVigente(cuandoPrueba, cuandoMiniatura),
        portada: cuandoPortada > 0,
        publicacion: Boolean(datosPublicacion),
      },
      imagenes: {
        miniatura: cuandoMiniatura || null,
        vista: cuandoVista || null,
        prueba: cuandoPrueba || null,
        portada: cuandoPortada || null,
        portadaVista: cuandoPortadaVista || null,
      },
      rutas: { carpeta, miniatura, portada, publicacion },
      titulo: datosPublicacion?.titulo || null,
      // Si ya se subió: id, enlace y si quedó privado o programado. Lo escribe subir-episodio.py.
      youtube: datosPublicacion?.youtube || null,
      // Qué va a cada plataforma. Lo arma `tools/plataformas.py`: acá no se decide nada.
      plataformas: datosPublicacion?.plataformas || null,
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
  // La CUADRADA de Spotify y Apple. No es la miniatura recortada: es otra composición.
  portada: (ep, o) => [
    path.join(RAIZ, 'tools/portada-episodio.py'),
    '--episodio', ep.numero,
    '--numero', String(o?.numero || '').slice(0, 12),
    '--frase', String(o?.frase || '').slice(0, 40),
    '--figuras', path.join(FUENTES, 'FOTOGRAMA_VICTOR.jpg'), path.join(FUENTES, 'FOTOGRAMA_DANIEL.jpg'),
    '--salida', ep.rutas.portada,
  ],
  probar: (ep) => [path.join(RAIZ, 'tools/prueba-miniatura.py'), '--miniatura', ep.rutas.miniatura],
  publicacion: (ep) => [path.join(RAIZ, 'tools/publicacion-episodio.py'), '--episodio', ep.nombre],

  // Los cuadros candidatos para recortar a los conductores. Hace falta para CADA episodio
  // nuevo: el del 4 no puede usar las caras del 1. Vic (10-12): «no tiene una opción para
  // subir un cuarto capítulo, como que murieron los tres».
  fotogramas: (ep) => [path.join(RAIZ, 'tools/miniatura-episodio.py'), '--video', ep.ruta,
                       '--contactos', ep.rutas.carpeta],

  // 🔴 SUBE DE VERDAD, y siempre en PRIVADO. La fecha se pone aparte, después de mirarlo.
  subir: (ep) => [path.join(RAIZ, 'tools/subir-episodio.py'), '--episodio', ep.nombre],
  programar: (ep, o) => [path.join(RAIZ, 'tools/subir-episodio.py'), '--episodio', ep.nombre,
                         '--programar', String(o?.fecha || '').slice(0, 16)],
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
    const [episodios, publicados, autorizado] = await Promise.all([
      listarEpisodios(),
      publicadosEnYoutube(),
      // El permiso para subir. Sólo se mira SI EXISTE el archivo: nunca se lee ni se manda
      // su contenido al navegador.
      existe(path.join(process.env.HOME || '', '.youtube-podcast-token.json')),
    ])
    return json({ ok: true, episodios, publicados, autorizado,
                  carpetas: { EPISODIOS, MINIATURAS, GRABACION } })
  }

  if (accion === 'tareas') {
    return json({ ok: true, tareas: [...tareas.values()].slice(-12) })
  }

  /* La imagen, para poder verla en la pantalla sin abrir el Finder.
     🔴 El navegador NO manda una ruta: manda qué episodio y cuál de las tres imágenes.
     El nombre del archivo se arma acá, igual que los argumentos de los programas. */
  if (accion === 'imagen') {
    const q = new URL(request.url).searchParams
    const episodios = await listarEpisodios()
    const ep = episodios.find((e) => e.nombre === q.get('episodio'))
    if (!ep) return noExiste()

    const CUALES = {
      miniatura: ep.rutas.miniatura,
      vista: ep.rutas.miniatura.replace(/\.jpg$/, '_VISTA.jpg'),
      prueba: ep.rutas.miniatura.replace(/\.jpg$/, '_PRUEBA.jpg'),
      portada: ep.rutas.portada,
      portadaVista: ep.rutas.portada.replace(/\.jpg$/, '_VISTA.jpg'),
    }
    const archivo = CUALES[q.get('cual')]
    if (!archivo || !(await existe(archivo))) return noExiste()

    return new Response(await readFile(archivo), {
      headers: { 'Content-Type': 'image/jpeg', 'Cache-Control': 'no-store' },
    })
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

  if (accion === 'publicacion' && !ep.pasos.transcripcion) {
    return json({ ok: false, error: 'primero hay que transcribir: los minutos de los capítulos salen de la transcripción' }, 400)
  }

  if (!PROGRAMAS[accion]) return noExiste()

  if (accion === 'miniatura' && !(await existe(path.join(FUENTES, `FONDO_EP${ep.numero}.png`)))) {
    return json({ ok: false, error: `falta el fondo: generalo primero (FONDO_EP${ep.numero}.png)` }, 400)
  }

  return json({ ok: true, tarea: lanzar(accion, ep, cuerpo) })
}

export const dynamic = 'force-dynamic'
