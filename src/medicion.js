/* ============================================================================
   MEDICIÓN PROPIA Y GRATIS (14-12-2026)

   Tres eventos, sin cookies, sin IP y sin terceros: «visita», «clic_consulta» (alguien va
   al buzón o empieza a escribir) y «consulta_enviada». Cada uno lleva de dónde llegó la
   persona: utm_source / utm_medium / utm_campaign del enlace o, si no hay, el sitio que la
   mandó (referrer). Se guarda el PRIMER origen de la visita (sessionStorage), así el clic y
   el envío quedan atribuidos a lo que la trajo, no a la última página interna.
   Lo recibe POST /api/evento (servidor). Si el navegador bloquea algo, no pasa nada: la web
   sigue funcionando igual.
============================================================================ */

const CLAVE = 'ddc_origen';

export function origen() {
  try { const g = sessionStorage.getItem(CLAVE); if (g) return JSON.parse(g); } catch { /* sin sessionStorage */ }
  let ref = '';
  try { ref = document.referrer ? new URL(document.referrer).hostname.replace(/^www\./, '') : ''; } catch { ref = ''; }
  if (ref && typeof location !== 'undefined' && ref === location.hostname.replace(/^www\./, '')) ref = '';
  const u = new URLSearchParams(typeof location !== 'undefined' ? location.search : '');
  const o = {
    fuente: (u.get('utm_source') || ref || 'directo').slice(0, 80),
    medio: (u.get('utm_medium') || (ref ? 'referencia' : '')).slice(0, 80),
    campana: (u.get('utm_campaign') || '').slice(0, 80),
    referente: ref.slice(0, 120),
  };
  try { sessionStorage.setItem(CLAVE, JSON.stringify(o)); } catch { /* nada */ }
  return o;
}

/** Texto corto para la columna `origen` de la consulta: «instagram / historia / jingle». */
export const origenTexto = () => { const o = origen(); return [o.fuente, o.medio, o.campana].filter(Boolean).join(' / ').slice(0, 200); };

/** Manda un evento. «visita» y «clic_consulta» cuentan una vez por visita; «consulta_enviada», cada envío. */
export function evento(tipo) {
  try {
    const k = 'ddc_ev_' + tipo;
    if (tipo !== 'consulta_enviada') { if (sessionStorage.getItem(k)) return; sessionStorage.setItem(k, '1'); }
  } catch { /* sin sessionStorage: igual se manda */ }
  const cuerpo = JSON.stringify({ tipo, ...origen(), ruta: typeof location !== 'undefined' ? location.pathname : '' });
  try {
    if (navigator.sendBeacon) navigator.sendBeacon('/api/evento', new Blob([cuerpo], { type: 'application/json' }));
    else fetch('/api/evento', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: cuerpo, keepalive: true });
  } catch { /* la medición nunca rompe la página */ }
}
