/* ============================================================================
   EVENTOS DE LA WEB Y CONSULTAS POR ORIGEN (14-12-2026) — corre SOLO en el servidor.

   Guarda: tipo (visita | clic_consulta | consulta_enviada), origen (fuente, medio, campaña,
   sitio que la mandó), ruta y fecha. NO guarda IP, navegador ni nada que identifique.

   Dónde:
   · Supabase del podcast, tabla `eventos_web` (sql/07_eventos_web.sql). 🔴 Esa tabla la crea Vic
     en el SQL Editor (la cuenta de Supabase del podcast está separada a propósito y no se
     maneja desde esta Mac). Mientras no exista:
   · en localhost se guarda en datos-reels/eventos_web.jsonl (para probar y ver el panel);
   · en Vercel no hay disco donde escribir: se descarta en silencio (la web no se rompe).
============================================================================ */
import { appendFile, mkdir, readFile } from 'node:fs/promises'
import path from 'node:path'

const TIPOS = ['visita', 'clic_consulta', 'consulta_enviada']
const DATOS = path.join(process.cwd(), 'datos-reels')
const LOCAL = path.join(DATOS, 'eventos_web.jsonl')
const enVercel = () => !!process.env.VERCEL

const corto = (v, max) => (typeof v === 'string' ? v.trim().replace(/[\u0000-\u001f<>]/g, '').slice(0, max) : '')

function pedir(ruta, opciones = {}) {
  const base = process.env.NEXT_PUBLIC_SUPABASE_URL || process.env.SUPABASE_URL || process.env.VITE_SUPABASE_URL
  const clave = process.env.SUPABASE_SECRET_KEY
  if (!base || !clave) return null
  return fetch(`${base}/rest/v1/${ruta}`, { ...opciones, headers: { apikey: clave, Authorization: `Bearer ${clave}`, 'Content-Type': 'application/json', ...opciones.headers } })
}

/** Valida y guarda un evento. Devuelve { ok, donde }. Nunca tira error hacia el navegador. */
export async function registrarEvento(cuerpo = {}) {
  const tipo = TIPOS.includes(cuerpo.tipo) ? cuerpo.tipo : null
  if (!tipo) return { ok: false, donde: null }
  const fila = { tipo, origen_fuente: corto(cuerpo.fuente, 80) || 'directo', origen_medio: corto(cuerpo.medio, 80) || null,
    origen_campana: corto(cuerpo.campana, 80) || null, referente: corto(cuerpo.referente, 120) || null, ruta: corto(cuerpo.ruta, 120) || '/',
    entorno: enVercel() ? 'web' : 'local' }
  try {
    const r = pedir('eventos_web', { method: 'POST', headers: { Prefer: 'return=minimal' }, body: JSON.stringify(fila) })
    if (r && (await r).ok) return { ok: true, donde: 'supabase' }
  } catch { /* sin red o sin tabla: sigue abajo */ }
  if (enVercel()) return { ok: false, donde: 'descartado (falta la tabla eventos_web)' }
  await mkdir(DATOS, { recursive: true })
  await appendFile(LOCAL, JSON.stringify({ creado_en: new Date().toISOString(), ...fila }) + '\n')
  return { ok: true, donde: 'local' }
}

const nombreOrigen = (f) => [f.origen_fuente || 'directo', f.origen_medio].filter(Boolean).join(' / ')

/** Lo que muestra el panel: totales por tipo, por origen y si la tabla de Supabase ya existe. */
export async function resumenWeb(dias = 90) {
  const desde = new Date(Date.now() - dias * 86400000).toISOString()
  let filas = [], fuente = 'supabase', pendiente = null
  try {
    const r = pedir(`eventos_web?select=tipo,origen_fuente,origen_medio,creado_en,entorno&creado_en=gte.${desde}&order=creado_en.asc&limit=50000`)
    const resp = r && (await r)
    if (resp && resp.ok) filas = await resp.json()
    else { fuente = 'local'; pendiente = 'Falta crear la tabla eventos_web en Supabase (correr sql/07_eventos_web.sql en el SQL Editor). Hasta entonces solo se miden las visitas a localhost.' }
  } catch { fuente = 'local'; pendiente = 'Sin conexión con Supabase: se muestran solo los eventos locales.' }
  if (fuente === 'local') {
    try { filas = (await readFile(LOCAL, 'utf8')).split('\n').filter(Boolean).map((l) => { try { return JSON.parse(l) } catch { return null } }).filter((x) => x && x.creado_en >= desde) } catch { filas = [] }
  }
  const tot = { visita: 0, clic_consulta: 0, consulta_enviada: 0 }; const porOrigen = new Map(); const porDia = new Map()
  for (const f of filas) {
    if (!(f.tipo in tot)) continue
    tot[f.tipo]++
    const k = nombreOrigen(f); const o = porOrigen.get(k) || { origen: k, visita: 0, clic_consulta: 0, consulta_enviada: 0 }; o[f.tipo]++; porOrigen.set(k, o)
    const dia = String(f.creado_en).slice(0, 10); const d = porDia.get(dia) || { dia, visita: 0, clic_consulta: 0, consulta_enviada: 0 }; d[f.tipo]++; porDia.set(dia, d)
  }
  return { fuente, pendiente, dias, totales: tot, por_origen: [...porOrigen.values()].sort((a, b) => b.visita - a.visita), por_dia: [...porDia.values()].sort((a, b) => a.dia.localeCompare(b.dia)),
    solo_local: fuente === 'local' }
}

/** Consultas recibidas (no borradas) por origen. Solo cuenta: no lee ni devuelve datos de personas. */
export async function consultasPorOrigen() {
  try {
    const r = pedir('consultas?select=origen,tipo&borrada=eq.false&limit=10000')
    const resp = r && (await r)
    if (!resp || !resp.ok) return { ok: false, error: 'No se pudo leer la tabla consultas de Supabase.' }
    const filas = await resp.json(); const m = new Map()
    for (const f of filas) { const k = f.tipo === 'anonimo' ? 'anónima (no guarda origen)' : (f.origen || 'sin dato (antes del 14-12)'); m.set(k, (m.get(k) || 0) + 1) }
    return { ok: true, total: filas.length, por_origen: [...m.entries()].map(([origen, n]) => ({ origen, n })).sort((a, b) => b.n - a.n) }
  } catch { return { ok: false, error: 'Sin conexión con Supabase.' } }
}
