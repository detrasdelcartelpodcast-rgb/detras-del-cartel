import React, { useCallback, useEffect, useRef, useState } from 'react';
import { createPortal } from 'react-dom';
import {
  Clapperboard, X, Check, Loader2, AlertTriangle, FileText, Image as ImageIcon,
  ListOrdered, RefreshCw, Upload,
} from 'lucide-react';

/* ==========================================================================
   EPISODIOS — SOLO DESARROLLO (localhost)

   El panel desde el que se prepara un episodio para publicar, sin depender de un chat.
   Pedido de Vic (10-12-2026): *"porque mañana se cierra este chat y pierdo todo el
   conocimiento"*.

   Lee la carpeta de iCloud y, por cada capítulo, muestra qué falta y deja correr las
   herramientas de `tools/` con un botón. Habla con
   `app/api/episodios-local/[accion]/route.js`, que devuelve 404 en producción.

   🔴 SIN TOPE DE CANTIDAD: lo que haya en la carpeta es lo que se lista.
   🔴 Nada se publica desde acá. Prepara el material; publicar sigue siendo decisión de Vic.
========================================================================== */

const PASOS = [
  { id: 'transcripcion', nombre: 'Transcripción', icono: FileText },
  { id: 'subtitulos', nombre: 'Subtítulos', icono: FileText },
  { id: 'miniatura', nombre: 'Miniatura', icono: ImageIcon },
  { id: 'miniaturaProbada', nombre: 'Probada', icono: Check },
  { id: 'publicacion', nombre: 'Publicación', icono: ListOrdered },
];

const mmss = (s) => (s == null ? '—' : `${Math.floor(s / 60)} min`);

export default function Episodios() {
  const [abierto, setAbierto] = useState(false);
  const [datos, setDatos] = useState(null);
  const [tareas, setTareas] = useState([]);
  const [error, setError] = useState('');
  const [fondo, setFondo] = useState({});
  const token = useRef('');

  useEffect(() => {
    fetch('/api/episodios-local/token')
      .then((r) => (r.ok ? r.json() : null))
      .then((d) => { if (d?.token) token.current = d.token; })
      .catch(() => {});
  }, []);

  const pedir = useCallback(async (ruta, opciones = {}) => {
    const r = await fetch(`/api/episodios-local/${ruta}`, {
      ...opciones,
      headers: { 'x-episodios-token': token.current, 'Content-Type': 'application/json', ...(opciones.headers || {}) },
    });
    if (!r.ok) throw new Error(`${r.status}`);
    return r.json();
  }, []);

  const refrescar = useCallback(async () => {
    try {
      setError('');
      const [e, t] = await Promise.all([pedir('estado'), pedir('tareas')]);
      setDatos(e);
      setTareas(t.tareas || []);
    } catch (err) {
      setError('No se pudo leer la carpeta de episodios. ¿Está iCloud sincronizado?');
    }
  }, [pedir]);

  // Mientras el panel esté abierto y haya algo corriendo, se refresca solo.
  useEffect(() => {
    if (!abierto) return undefined;
    refrescar();
    const corriendo = tareas.some((t) => t.estado === 'corriendo');
    const t = setInterval(refrescar, corriendo ? 3000 : 15000);
    return () => clearInterval(t);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [abierto, refrescar, tareas.some((t) => t.estado === 'corriendo')]);

  async function correr(accion, ep, extra = {}) {
    try {
      const d = await pedir(accion, { method: 'POST', body: JSON.stringify({ episodio: ep.nombre, ...extra }) });
      if (!d.ok) { setError(d.error || 'falló'); return; }
      setError('');
      refrescar();
    } catch { setError('no se pudo ejecutar'); }
  }

  if (!abierto) {
    return (
      <button
        onClick={() => setAbierto(true)}
        title="Episodios"
        className="p-2 rounded-xl text-gray-400 hover:text-white hover:bg-gray-700 transition"
      >
        <Clapperboard size={18} />
      </button>
    );
  }

  const publicados = datos?.publicados || [];

  return (
    <>
      <button onClick={() => setAbierto(false)} className="p-2 rounded-xl bg-amber-500 text-gray-900">
        <Clapperboard size={18} />
      </button>

      {/* 🔴 El panel va por un PORTAL a <body>, no acá adentro. La barra flotante tiene
          `backdrop-blur`, y un filtro crea un bloque contenedor: un hijo con `position: fixed`
          se posiciona respecto de la barra, no de la pantalla, y el panel no se veía.
          Comprobado el 10-12-2026 con una captura del navegador. */}
      {createPortal(
      <div className="fixed inset-0 z-[10000] bg-black/70 flex items-start justify-center overflow-auto p-4"
           onClick={(e) => { if (e.target === e.currentTarget) setAbierto(false); }}>
        <div className="bg-gray-900 text-gray-100 rounded-2xl border border-gray-700 shadow-2xl w-full max-w-5xl my-6">
          <div className="flex items-center justify-between px-5 py-4 border-b border-gray-800">
            <div className="flex items-center gap-2">
              <Clapperboard size={18} className="text-amber-400" />
              <span className="font-bold">Episodios</span>
              <span className="text-xs text-gray-500">
                {datos ? `${datos.episodios.length} en la carpeta · ${publicados.length} en el canal` : 'leyendo…'}
              </span>
            </div>
            <div className="flex items-center gap-1">
              <button onClick={refrescar} className="p-2 rounded-lg hover:bg-gray-800" title="Releer la carpeta">
                <RefreshCw size={16} />
              </button>
              <button onClick={() => setAbierto(false)} className="p-2 rounded-lg hover:bg-gray-800">
                <X size={16} />
              </button>
            </div>
          </div>

          {error && (
            <div className="mx-5 mt-4 flex items-start gap-2 text-sm text-amber-300 bg-amber-500/10 border border-amber-500/30 rounded-xl p-3">
              <AlertTriangle size={16} className="mt-0.5 shrink-0" />
              <span>{error}</span>
            </div>
          )}

          <div className="p-5 space-y-4">
            {!datos && <div className="text-sm text-gray-500 flex items-center gap-2"><Loader2 size={14} className="animate-spin" /> leyendo la carpeta…</div>}

            {datos?.episodios.map((ep) => {
              const enCanal = publicados.find((p) => (p.titulo || '').includes(`#${Number(ep.numero)}`));
              const f = fondo[ep.nombre] || {};
              return (
                <div key={ep.nombre} className="rounded-2xl border border-gray-800 bg-gray-950/60 p-4 space-y-3">
                  <div className="flex items-center justify-between gap-3 flex-wrap">
                    <div>
                      <div className="font-bold">
                        CAP {ep.numero}
                        {enCanal && <span className="ml-2 text-[10px] font-mono uppercase bg-red-600/20 text-red-300 px-2 py-0.5 rounded">en el canal</span>}
                      </div>
                      <div className="text-xs text-gray-500 font-mono">{ep.archivo} · {ep.pesoMB} MB · {mmss(ep.duracionSeg)}</div>
                    </div>
                    <div className="flex gap-1.5 flex-wrap">
                      {PASOS.map(({ id, nombre }) => (
                        <span key={id}
                              className={`text-[10px] font-mono uppercase px-2 py-1 rounded ${ep.pasos[id] ? 'bg-emerald-500/15 text-emerald-300' : 'bg-gray-800 text-gray-500'}`}>
                          {ep.pasos[id] ? '✓' : '·'} {nombre}
                        </span>
                      ))}
                    </div>
                  </div>

                  <div className="flex gap-2 flex-wrap items-center">
                    <button onClick={() => correr('transcribir', ep)}
                            className="text-xs font-bold px-3 py-1.5 rounded-lg bg-gray-800 hover:bg-gray-700">
                      {ep.pasos.transcripcion ? 'Rehacer transcripción' : 'Transcribir'}
                    </button>

                    <div className="flex items-center gap-1.5 bg-gray-800/60 rounded-lg p-1">
                      <input value={f.numero ?? ''} placeholder="el dato"
                             onChange={(e) => setFondo((s) => ({ ...s, [ep.nombre]: { ...f, numero: e.target.value } }))}
                             className="w-20 bg-transparent text-xs px-2 py-1 outline-none placeholder-gray-600" />
                      <input value={f.frase ?? ''} placeholder="la frase en rojo"
                             onChange={(e) => setFondo((s) => ({ ...s, [ep.nombre]: { ...f, frase: e.target.value } }))}
                             className="w-32 bg-transparent text-xs px-2 py-1 outline-none placeholder-gray-600" />
                      <button onClick={() => correr('fondo', ep, { numero: f.numero, frase: f.frase })}
                              disabled={!f.numero || !f.frase}
                              className="text-xs font-bold px-2.5 py-1 rounded-md bg-gray-700 hover:bg-gray-600 disabled:opacity-30">
                        Fondo
                      </button>
                    </div>

                    <button onClick={() => correr('miniatura', ep)}
                            className="text-xs font-bold px-3 py-1.5 rounded-lg bg-gray-800 hover:bg-gray-700">
                      Miniatura
                    </button>
                    <button onClick={() => correr('probar', ep)} disabled={!ep.pasos.miniatura}
                            className="text-xs font-bold px-3 py-1.5 rounded-lg bg-gray-800 hover:bg-gray-700 disabled:opacity-30">
                      Probar en todas
                    </button>
                    <button onClick={() => correr('publicacion', ep)} disabled={!ep.pasos.transcripcion}
                            className="text-xs font-bold px-3 py-1.5 rounded-lg bg-gray-800 hover:bg-gray-700 disabled:opacity-30">
                      Borrador de publicación
                    </button>

                    <a href="https://studio.youtube.com" target="_blank" rel="noopener noreferrer"
                       className="text-xs font-bold px-3 py-1.5 rounded-lg bg-red-600/20 text-red-300 hover:bg-red-600/30 inline-flex items-center gap-1.5">
                      <Upload size={13} /> Subir a YouTube
                    </a>
                  </div>

                  {ep.titulo && <div className="text-xs text-gray-400 font-mono">{ep.titulo}</div>}
                </div>
              );
            })}

            {tareas.length > 0 && (
              <div className="pt-2">
                <div className="text-[10px] font-mono uppercase tracking-widest text-gray-600 mb-2">Lo que corrió</div>
                <div className="space-y-1.5">
                  {tareas.slice().reverse().map((t) => (
                    <div key={t.id} className="text-xs font-mono flex items-start gap-2">
                      {t.estado === 'corriendo' && <Loader2 size={12} className="animate-spin text-amber-400 mt-0.5 shrink-0" />}
                      {t.estado === 'listo' && <Check size={12} className="text-emerald-400 mt-0.5 shrink-0" />}
                      {t.estado === 'error' && <AlertTriangle size={12} className="text-red-400 mt-0.5 shrink-0" />}
                      <span className="text-gray-500 shrink-0">{t.accion} · {t.episodio.replace('DETRAS DEL CARTEL - ', '')}</span>
                      <span className="text-gray-600 truncate">{t.lineas[t.lineas.length - 1] || ''}</span>
                      {t.segundos != null && <span className="text-gray-700 shrink-0">{t.segundos}s</span>}
                    </div>
                  ))}
                </div>
              </div>
            )}

            <p className="text-[11px] text-gray-600 leading-relaxed pt-2 border-t border-gray-800">
              🔴 Acá no se publica nada: se prepara el material. Subir a YouTube abre Studio
              con la cuenta del podcast, y el video, la miniatura, los capítulos y el .srt se
              cargan ahí. Todo lo que corre es local, 0 tokens.
            </p>
          </div>
        </div>
      </div>, document.body)}
    </>
  );
}
