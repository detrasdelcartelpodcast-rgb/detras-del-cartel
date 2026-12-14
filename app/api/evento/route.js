/* POST /api/evento → { ok } — medición propia de la web (lib/eventos.js). Público a propósito
   (lo llama cualquier visitante), por eso solo acepta tres tipos fijos y textos cortos, y nunca
   devuelve datos. Sin cookies, sin IP. */
import { registrarEvento } from '../../../lib/eventos.js'

export async function POST(req) {
  const sinCache = { 'Cache-Control': 'no-store' }
  try {
    const texto = await req.text()
    if (texto.length > 2000) return Response.json({ ok: false }, { status: 413, headers: sinCache })
    let cuerpo = {}; try { cuerpo = JSON.parse(texto || '{}') } catch { cuerpo = {} }
    const r = await registrarEvento(cuerpo)
    return Response.json({ ok: r.ok }, { status: r.ok ? 200 : 202, headers: sinCache })
  } catch (e) {
    console.error('evento:', e?.message)
    return Response.json({ ok: false }, { status: 202, headers: sinCache })
  }
}
