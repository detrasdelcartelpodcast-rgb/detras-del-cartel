import React, { useCallback, useEffect, useState } from 'react';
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
  { id: 'portada', nombre: 'Portada', icono: ImageIcon },
  { id: 'publicacion', nombre: 'Publicación', icono: ListOrdered },
];

const mmss = (s) => (s == null ? '—' : `${Math.floor(s / 60)} min`);

/* Las tres imágenes que deja la herramienta, con qué es cada una. Vic (10-12): *"presioné
   miniatura, pensando que iba a haber algo y veo que se generaron dos cosas, no sé cómo
   funciona, tiene preview?"*. Se ven acá adentro, no en el Finder. */
const IMAGENES = [
  { cual: 'miniatura', rotulo: 'Miniatura', ayuda: 'La que se sube a YouTube · 1280×720' },
  { cual: 'vista', rotulo: 'Control', ayuda: 'La misma grande y, abajo, al tamaño real en que se ve (360 px)' },
  { cual: 'prueba', rotulo: 'Prueba en 8 lugares', ayuda: 'Feed, buscador, lista, escritorio, el reproductor de la web (con el botón de play encima) y Spotify/Apple en cuadrado' },
  { cual: 'portada', rotulo: 'Portada cuadrada', ayuda: 'La de Spotify y Apple · 3000×3000. NO es la miniatura recortada: es otra composición' },
  { cual: 'portadaVista', rotulo: 'Portada · control', ayuda: 'La portada a los dos tamaños en que se ve de verdad en Spotify (300 px y 56 px)' },
];

/* Qué imagen usa cada plataforma y cómo se publica en cada una.
   Pedido de Vic (10-12): *"debería estar separado, hoy está todo mezclado, y quiero ver cómo
   va a quedar cada uno"*. El contenido de cada pestaña lo arma `tools/plataformas.py`:
   acá sólo se muestra. Agregar una plataforma mañana no toca esta pantalla. */
const PUBLICA = {
  api: { texto: 'La app puede subirlo', color: 'bg-emerald-500/15 text-emerald-300' },
  a_mano: { texto: 'Se sube a mano', color: 'bg-amber-500/15 text-amber-300' },
  hereda: { texto: 'No se carga nada', color: 'bg-sky-500/15 text-sky-300' },
};

const IMAGEN_DE = { rectangular: 'miniatura', cuadrada: 'portada' };

const rotuloCampo = (k) => k.replace(/_/g, ' ').replace(/^./, (c) => c.toUpperCase());

function Campo({ nombre, campo }) {
  const v = campo?.valor;
  const texto = Array.isArray(v) ? v.join(' · ') : v == null ? '' : String(v);
  const largo = texto.length;
  const pasado = campo?.limite && largo > campo.limite;
  return (
    <div className="border-t border-gray-800 py-2">
      <div className="flex items-baseline justify-between gap-3">
        <div className="text-[10px] font-mono uppercase tracking-wide text-gray-500">{rotuloCampo(nombre)}</div>
        {campo?.limite != null && (
          <div className={`text-[10px] font-mono ${pasado ? 'text-red-400' : 'text-gray-600'}`}>
            {largo}/{campo.limite}
          </div>
        )}
      </div>
      {texto ? (
        <div className={`text-xs whitespace-pre-wrap break-words mt-0.5 ${texto.length > 300 ? 'max-h-40 overflow-auto' : ''}`}>
          {texto}
        </div>
      ) : (
        <div className="text-xs text-gray-600 italic mt-0.5">— lo decidís vos</div>
      )}
      {campo?.nota && <div className="text-[11px] text-gray-500 mt-1">{campo.nota}</div>}
    </div>
  );
}

/* Una imagen del episodio. No puede ir en un `src` común: el permiso viaja en una cabecera
   propia (es el candado que impide que esto se pueda pedir desde cualquier otro sitio), y
   una etiqueta <img> no manda cabeceras. Así que se trae por fetch y se muestra desde la
   memoria del navegador. `sello` es la fecha del archivo: cuando se rehace la miniatura
   cambia el sello y la imagen se vuelve a pedir sola, sin caché vieja. */
function Imagen({ episodio, cual, sello, token, className }) {
  const [url, setUrl] = useState(null);

  useEffect(() => {
    if (!sello || !token) return undefined;
    let vivo = true;
    let creada = null;
    fetch(`/api/episodios-local/imagen?episodio=${encodeURIComponent(episodio)}&cual=${cual}&t=${sello}`,
          { headers: { 'x-episodios-token': token } })
      .then((r) => (r.ok ? r.blob() : null))
      .then((b) => { if (b && vivo) { creada = URL.createObjectURL(b); setUrl(creada); } })
      .catch(() => {});
    return () => { vivo = false; if (creada) URL.revokeObjectURL(creada); };
  }, [episodio, cual, sello, token]);

  if (!url) return <div className={`${className} bg-gray-800 animate-pulse`} />;
  return <img src={url} alt={cual} className={className} />;
}

export default function Episodios() {
  const [abierto, setAbierto] = useState(false);
  const [datos, setDatos] = useState(null);
  const [tareas, setTareas] = useState([]);
  const [error, setError] = useState('');
  const [fondo, setFondo] = useState({});
  const [mirando, setMirando] = useState(null);
  const [pestana, setPestana] = useState({});     // qué plataforma mira, por episodio
  const [token, setToken] = useState('');

  useEffect(() => {
    fetch('/api/episodios-local/token')
      .then((r) => (r.ok ? r.json() : null))
      .then((d) => { if (d?.token) setToken(d.token); })
      .catch(() => {});
  }, []);

  const pedir = useCallback(async (ruta, opciones = {}) => {
    const r = await fetch(`/api/episodios-local/${ruta}`, {
      ...opciones,
      headers: { 'x-episodios-token': token, 'Content-Type': 'application/json', ...(opciones.headers || {}) },
    });
    if (!r.ok) throw new Error(`${r.status}`);
    return r.json();
  }, [token]);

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
    if (!abierto || !token) return undefined;   // sin el permiso todavía, no se pide nada
    refrescar();
    const corriendo = tareas.some((t) => t.estado === 'corriendo');
    const t = setInterval(refrescar, corriendo ? 3000 : 15000);
    return () => clearInterval(t);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [abierto, token, refrescar, tareas.some((t) => t.estado === 'corriendo')]);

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
                              title="Dibuja el fondo con el texto. No usa ninguna IA."
                              className="text-xs font-bold px-2.5 py-1 rounded-md bg-gray-700 hover:bg-gray-600 disabled:opacity-30">
                        1 · Fondo
                      </button>
                    </div>

                    <button onClick={() => correr('miniatura', ep)}
                            title="Pega los dos recortes sobre el fondo y guarda la miniatura + la hoja de control"
                            className="text-xs font-bold px-3 py-1.5 rounded-lg bg-gray-800 hover:bg-gray-700">
                      2 · Miniatura
                    </button>
                    <button onClick={() => correr('portada', ep, { numero: f.numero, frase: f.frase })}
                            disabled={!f.numero || !f.frase}
                            title="La CUADRADA de Spotify y Apple (3000×3000). Usa el mismo dato y la misma frase que el fondo."
                            className="text-xs font-bold px-3 py-1.5 rounded-lg bg-gray-800 hover:bg-gray-700 disabled:opacity-30">
                      Portada cuadrada
                    </button>
                    <button onClick={() => correr('probar', ep)} disabled={!ep.pasos.miniatura}
                            title="La mete en los 8 lugares donde se va a ver de verdad"
                            className="text-xs font-bold px-3 py-1.5 rounded-lg bg-gray-800 hover:bg-gray-700 disabled:opacity-30">
                      3 · Probar en todas
                    </button>
                    <button onClick={() => correr('publicacion', ep)} disabled={!ep.pasos.transcripcion}
                            className="text-xs font-bold px-3 py-1.5 rounded-lg bg-gray-800 hover:bg-gray-700 disabled:opacity-30">
                      Borrador de publicación
                    </button>

                    {/* 🔴 Sube DE VERDAD, por la API, y siempre en privado. Vic (10-12):
                        «nada de Studio, todo interno, no me mandes a otro lado». */}
                    {ep.youtube?.video_id ? (
                      <a href={ep.youtube.url} target="_blank" rel="noopener noreferrer"
                         className="text-xs font-bold px-3 py-1.5 rounded-lg bg-emerald-600/20 text-emerald-300 hover:bg-emerald-600/30 inline-flex items-center gap-1.5">
                        <Check size={13} /> {ep.youtube.estado === 'programado'
                          ? `Programado ${ep.youtube.estreno}` : 'Subido · privado'}
                      </a>
                    ) : (
                      <button onClick={() => correr('subir', ep)}
                              disabled={!datos?.autorizado || !ep.pasos.miniatura || !ep.pasos.publicacion}
                              title={!datos?.autorizado
                                ? 'Falta autorizar la cuenta del podcast (una sola vez)'
                                : 'Sube el video, la miniatura, los subtítulos y lo mete en la lista del podcast. Queda PRIVADO.'}
                              className="text-xs font-bold px-3 py-1.5 rounded-lg bg-red-600/20 text-red-300 hover:bg-red-600/30 disabled:opacity-30 inline-flex items-center gap-1.5">
                        <Upload size={13} /> Subir a YouTube (privado)
                      </button>
                    )}

                    <button onClick={() => correr('fotogramas', ep)}
                            title="Saca cuadros candidatos del video para recortar a los conductores. Hace falta en cada episodio nuevo."
                            className="text-xs font-bold px-3 py-1.5 rounded-lg bg-gray-800 hover:bg-gray-700">
                      Fotogramas
                    </button>
                  </div>

                  {/* Lo que la herramienta dejó, para mirarlo acá. Clic = grande. */}
                  {ep.imagenes.miniatura ? (
                    <div className="flex gap-3 flex-wrap pt-1">
                      {IMAGENES.filter(({ cual }) => ep.imagenes[cual]).map(({ cual, rotulo, ayuda }) => (
                        <button key={cual} title={ayuda}
                                onClick={() => setMirando({ episodio: ep.nombre, cual, rotulo, ayuda, sello: ep.imagenes[cual] })}
                                className="group text-left">
                          <Imagen episodio={ep.nombre} cual={cual} sello={ep.imagenes[cual]} token={token}
                                  className="w-40 aspect-video object-cover rounded-lg border border-gray-800 group-hover:border-amber-400 transition" />
                          <div className="text-[10px] font-mono uppercase tracking-wide text-gray-500 group-hover:text-amber-400 mt-1">
                            {rotulo}
                          </div>
                        </button>
                      ))}
                    </div>
                  ) : (
                    <div className="text-[11px] text-gray-500">
                      Todavía no hay miniatura. Escribí <b>el dato</b> y <b>la frase en rojo</b>,
                      apretá <b>1 · Fondo</b> y después <b>2 · Miniatura</b>.
                    </div>
                  )}

                  {ep.imagenes.miniatura && !ep.pasos.miniaturaProbada && ep.imagenes.prueba && (
                    <div className="text-[11px] text-amber-300/80">
                      La miniatura se rehizo después de la última prueba: volvé a apretar <b>3 · Probar en todas</b>.
                    </div>
                  )}

                  {/* ─────────── Qué va a cada plataforma, separado ─────────── */}
                  {ep.plataformas && (() => {
                    const ids = Object.keys(ep.plataformas);
                    const cual = pestana[ep.nombre] || ids[0];
                    const p = ep.plataformas[cual];
                    const sello = ep.imagenes[IMAGEN_DE[p.imagen_que_usa]];
                    const publica = PUBLICA[p.publica] || {};
                    return (
                      <div className="rounded-xl border border-gray-800 bg-black/30 mt-1">
                        <div className="flex items-center gap-1 p-1.5 border-b border-gray-800">
                          {ids.map((id) => (
                            <button key={id}
                                    onClick={() => setPestana((s) => ({ ...s, [ep.nombre]: id }))}
                                    className={`text-xs font-bold px-3 py-1.5 rounded-lg transition ${
                                      id === cual ? 'bg-gray-800 text-white' : 'text-gray-500 hover:text-gray-300'}`}>
                              {ep.plataformas[id].nombre}
                            </button>
                          ))}
                        </div>

                        <div className="p-3 flex gap-4 items-start flex-wrap">
                          <div className="shrink-0">
                            {sello ? (
                              <button onClick={() => setMirando({
                                        episodio: ep.nombre, cual: IMAGEN_DE[p.imagen_que_usa], sello,
                                        rotulo: `Imagen de ${p.nombre}`,
                                        ayuda: p.imagen_que_usa === 'cuadrada'
                                          ? 'Portada cuadrada del episodio · 3000×3000'
                                          : 'Miniatura · 1280×720',
                                      })}
                                      className="block group">
                                <Imagen episodio={ep.nombre} cual={IMAGEN_DE[p.imagen_que_usa]} sello={sello} token={token}
                                        className={`rounded-lg border border-gray-800 group-hover:border-amber-400 transition object-cover ${
                                          p.imagen_que_usa === 'cuadrada' ? 'w-32 h-32' : 'w-32 aspect-video'}`} />
                              </button>
                            ) : (
                              <div className={`rounded-lg border border-dashed border-gray-800 grid place-items-center text-[10px] text-gray-600 text-center px-2 ${
                                    p.imagen_que_usa === 'cuadrada' ? 'w-32 h-32' : 'w-32 h-[72px]'}`}>
                                falta la {p.imagen_que_usa}
                              </div>
                            )}
                            <div className="text-[10px] font-mono uppercase text-gray-600 mt-1 text-center w-32">
                              {p.imagen_que_usa}
                            </div>
                          </div>

                          <div className="flex-1 min-w-[260px]">
                            <div className="flex items-center gap-2 flex-wrap mb-1">
                              <span className={`text-[10px] font-mono uppercase px-2 py-0.5 rounded ${publica.color}`}>
                                {publica.texto}
                              </span>
                              <span className="text-[11px] text-gray-500">{p.estado}</span>
                            </div>
                            {/* Los pasos para esta plataforma, acá adentro: nada de buscar
                                las instrucciones en otro lado (Vic, 10-12). */}
                            {p.pasos?.length > 0 && (
                              <div className="rounded-lg bg-gray-900/70 border border-gray-800 p-2.5 mb-1">
                                <div className="text-[10px] font-mono uppercase tracking-wide text-gray-500 mb-1">
                                  Cómo se publica acá
                                </div>
                                <ol className="text-[11px] text-gray-400 space-y-1 list-decimal list-inside">
                                  {p.pasos.map((x, i) => <li key={i}>{x}</li>)}
                                </ol>
                                {Object.keys(p.enlaces || {}).length > 0 && (
                                  <div className="flex gap-3 flex-wrap mt-2">
                                    {Object.entries(p.enlaces).map(([rotulo, url]) => (
                                      <a key={url} href={url} target="_blank" rel="noopener noreferrer"
                                         className="text-[11px] text-amber-400 hover:underline">
                                        {rotulo} ↗
                                      </a>
                                    ))}
                                  </div>
                                )}
                              </div>
                            )}
                            {Object.entries(p.campos).map(([k, campo]) => (
                              <Campo key={k} nombre={k} campo={campo} />
                            ))}
                          </div>
                        </div>
                      </div>
                    );
                  })()}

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

            {datos && !datos.autorizado && (
              <div className="flex items-start gap-2 text-xs text-amber-300 bg-amber-500/10 border border-amber-500/30 rounded-xl p-3">
                <AlertTriangle size={15} className="mt-0.5 shrink-0" />
                <div>
                  <b>Falta autorizar la cuenta del podcast en YouTube.</b> Es una sola vez y son
                  dos minutos: el login de Google no lo puede hacer un programa. En la terminal:
                  <div className="font-mono text-[11px] text-amber-200/80 mt-1 select-all">
                    python3 tools/youtube-auth.py
                  </div>
                  Elegí la cuenta del podcast, no la de InmoValue. Después el botón de subir
                  se enciende solo.
                </div>
              </div>
            )}

            <div className="text-[11px] text-gray-600 leading-relaxed pt-2 border-t border-gray-800 space-y-1.5">
              <p>
                <b className="text-gray-500">El orden es 1 → 2 → 3.</b> «1 · Fondo» dibuja el fondo
                con el texto (sin IA). «2 · Miniatura» le pega encima los recortes de ustedes dos y
                deja <b>dos</b> archivos: la miniatura que se sube y una hoja de control que la
                muestra además al tamaño chico real. «3 · Probar en todas» arma una tercera imagen
                con la miniatura metida en los 8 lugares donde se va a ver. Las tres se miran acá:
                clic en cualquiera.
              </p>
              <p>
                <b className="text-gray-500">Subir a YouTube</b> sube de verdad, por la API
                oficial: el video, la miniatura, los subtítulos, y lo mete en la lista del
                programa marcada como podcast (eso es lo que lo hace entrar en YouTube Music).
                🔴 <b>Siempre queda PRIVADO.</b> La fecha de estreno se pone después, cuando lo
                mires. En Spotify se sube a mano, que no tiene API: la pestaña de Spotify tiene
                todo listo para pegar. En Apple no se carga nada.
              </p>
            </div>
          </div>
        </div>
      </div>, document.body)}

      {/* Visor: la imagen grande, como se ve de verdad. */}
      {mirando && createPortal(
        <div className="fixed inset-0 z-[10001] bg-black/90 flex flex-col items-center justify-center p-4 cursor-zoom-out"
             onClick={() => setMirando(null)}>
          <div className="max-w-6xl w-full" onClick={(e) => e.stopPropagation()}>
            <div className="flex items-start justify-between gap-4 mb-2">
              <div>
                <div className="text-sm font-bold text-white">
                  {mirando.rotulo} · CAP {mirando.episodio.match(/CAP\s*(\d+)/i)?.[1]}
                </div>
                <div className="text-xs text-gray-400">{mirando.ayuda}</div>
              </div>
              <button onClick={() => setMirando(null)} className="p-2 rounded-lg text-gray-400 hover:bg-gray-800 hover:text-white">
                <X size={18} />
              </button>
            </div>
            <Imagen episodio={mirando.episodio} cual={mirando.cual} sello={mirando.sello} token={token}
                    className="w-full rounded-xl border border-gray-700" />
          </div>
        </div>, document.body)}
    </>
  );
}
