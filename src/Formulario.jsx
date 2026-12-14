import React, { useEffect, useRef, useState } from 'react';
import Script from 'next/script';
import { Send, Check, Loader2, ShieldCheck, ChevronDown } from 'lucide-react';
import { PAISES, PAIS_POR_DEFECTO, armarTelefono, telefonoValido } from '../lib/telefono';
import { evento, origenTexto } from './medicion'; // 14-12-2026: medición propia (src/medicion.js)

/* 🔴 Cloudflare Turnstile (28-11-2026): el campo trampa (`web`) y el cronómetro (`demora`) de
   más abajo los lee y los manda el propio navegador — cualquiera que abra las herramientas de
   desarrollador los saltea a mano. Turnstile lo valida el SERVIDOR contra Cloudflare (ver
   `lib/consultas.js`), así que no se puede falsificar desde acá. Es invisible para quien
   escribe: no pide elegir semáforos ni tildar casillas.
   La clave pública (Site Key) no es secreta — viaja al navegador a propósito, es lo normal en
   este tipo de widgets. La Secreta vive solo en el servidor. */
const TURNSTILE_SITE_KEY = process.env.NEXT_PUBLIC_TURNSTILE_SITE_KEY;

/* ==========================================================================
   PROPONÉ UN TEMA — formulario que guarda en la base

   Reemplaza al `mailto:` anterior. Lo que se escribe acá va a /api/consulta,
   que es la única que puede escribir en la base (con la clave secreta, del
   lado del servidor).

   Los tres caminos de la primera pregunta cambian lo que se pide:
    · programa → nombre, contacto y zona son opcionales
    · privado  → hace falta mail o WhatsApp (con uno alcanza)
    · anónimo  → no se pide ni se guarda NINGÚN dato que identifique
========================================================================== */

const OPCIONES = [
  { id: 'programa', titulo: 'Háblenlo en el programa', ayuda: 'Entra en la lista de temas que estamos preparando.' },
  { id: 'privado', titulo: 'Prefiero que me contesten a mí', ayuda: 'Te escribimos por mail o WhatsApp. No sale al aire.' },
  { id: 'anonimo', titulo: 'Prefiero no dar mi nombre', ayuda: 'No te pedimos ningún dato. Ni sabemos quién sos.' },
];

const GRACIAS = {
  programa: 'Lo leemos los dos. Si da para un episodio, lo vas a escuchar — contado sin tu nombre. Los temas más repetidos son los que salen primero.',
  privado: 'Te escribimos nosotros por donde nos dejaste. Puede tardar unos días: somos dos y contestamos uno por uno.',
  anonimo: 'No sabemos quién sos y así queda. Lo leemos igual, y si sirve para un episodio lo vamos a contar.',
};

const campo =
  'w-full bg-input text-fg border border-line/10 rounded-xl px-3.5 py-2.5 text-sm placeholder:text-faint focus:outline-none focus:border-accent transition';

/* El mismo campo pero SIN el ancho. 🔴 No alcanza con agregarle otro ancho al lado: `w-full`
   y un ancho fijo son las dos reglas del mismo tipo, y cuál gana lo decide el orden en que
   Tailwind las escribe, no el orden en que uno las pone. Al selector de país se le estiraba
   el ancho completo y tapaba al campo del número. Se le saca y se le pone el que corresponde. */
const campoSinAncho = campo.replace('w-full ', '');

/* 🔴 «(opcional)» va en el naranja de la marca y no en gris (Vic, 11-10-2026: «para que se
   note bien que es opcional»). En gris se lee como letra chica —lo que uno saltea— y el
   efecto era el contrario al buscado: la gente completaba campos creyendo que eran
   obligatorios. `accent` está definido para los dos modos, día y noche, así que se lee en
   los dos; un naranja fijo se perdería sobre el fondo crema del modo día. */
const opcional = 'text-accent font-semibold';

export default function Formulario({ config }) {
  // El formulario arranca cerrado: en la landing solo se ve el botón, y se
  // despliega cuando alguien quiere escribir. Abierto todo el tiempo ocupaba
  // media pantalla y empujaba el resto de la página para abajo.
  const [desplegado, setDesplegado] = useState(false);
  const [tipo, setTipo] = useState('programa');
  const [enviando, setEnviando] = useState(false);
  const [error, setError] = useState('');
  const [listo, setListo] = useState(null);
  const [pais, setPais] = useState(PAIS_POR_DEFECTO);
  const abierto = useRef(Date.now()); // para distinguir a una persona de un robot
  const caja = useRef(null);

  // El botón del pie del celular lleva a #buzon: si alguien llega por ahí,
  // el formulario tiene que abrirse solo, no obligarlo a un clic más.
  useEffect(() => {
    const abrirSiVienenAlBuzon = () => {
      if (window.location.hash === '#buzon') setDesplegado(true);
    };
    abrirSiVienenAlBuzon();
    window.addEventListener('hashchange', abrirSiVienenAlBuzon);
    return () => window.removeEventListener('hashchange', abrirSiVienenAlBuzon);
  }, []);

  function desplegar() {
    setDesplegado(true);
    // Da tiempo a que aparezca para poder llevar la vista al primer campo.
    setTimeout(() => caja.current?.querySelector('input[name="tema"]')?.focus({ preventScroll: true }), 60);
  }

  // El ejemplo del campo sigue al país elegido: un uruguayo no tiene por qué ver "11 5555 5555".
  const ejemploDelPais =
    PAISES.find((p) => p.codigo === pais)?.ejemplo ?? PAISES[0].ejemplo;

  const anonima = tipo === 'anonimo';
  const privada = tipo === 'privado';

  async function enviar(e) {
    e.preventDefault();
    setError('');
    const datos = Object.fromEntries(new FormData(e.currentTarget));

    /* 🔴 El teléfono se revisa ACÁ y también en el servidor y en la base. Acá es sólo
       para avisar en el momento, sin tener que mandar el formulario; lo que de verdad
       protege son las otras dos, porque esta se puede saltear. */
    const tel = datos.telefono?.trim();
    if (tel && !telefonoValido(tel)) {
      return setError('Revisá el teléfono: faltan números.');
    }

    if (privada && !datos.email?.trim() && !tel) {
      return setError('Dejanos un mail o un WhatsApp para poder contestarte.');
    }

    setEnviando(true);
    try {
      const r = await fetch('/api/consulta', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          tipo,
          tema: datos.tema,
          detalle: datos.detalle,
          nombre: datos.nombre,
          email: datos.email,
          // Se manda ya con el país adelante: "+54 11 5555 5555".
          telefono: armarTelefono(datos.pais, datos.telefono),
          zona: datos.zona,
          permiso_uso: datos.permiso_uso === 'on',
          // De dónde llegó (utm o sitio que la mandó). En las anónimas el servidor y la base lo borran igual.
          origen: tipo === 'anonimo' ? null : origenTexto(),
          web: datos.web, // trampa para robots: tiene que llegar vacío
          demora: Date.now() - abierto.current,
          turnstileToken: datos['cf-turnstile-response'], // lo valida el servidor, no el navegador
        }),
      });
      const respuesta = await r.json();
      if (!r.ok || !respuesta.ok) throw new Error(respuesta.error || 'No pudimos guardarlo.');
      setListo(tipo);
      evento('consulta_enviada');
    } catch (e) {
      setError(e.message);
    }
    setEnviando(false);
  }

  if (listo) {
    return (
      <div className="bg-card border border-line/5 rounded-3xl p-7 md:p-9 text-center space-y-3">
        <div className="w-11 h-11 rounded-full bg-accent/15 text-accent grid place-items-center mx-auto">
          <Check size={22} />
        </div>
        <h3 className="text-lg md:text-xl font-bold text-fg">Gracias por confiarnos esto.</h3>
        <p className="text-sm text-soft leading-relaxed max-w-md mx-auto">{GRACIAS[listo]}</p>
      </div>
    );
  }

  if (!desplegado) {
    return (
      <div className="space-y-3">
        <button
          onClick={desplegar}
          className="inline-flex items-center gap-2 px-6 py-3.5 rounded-xl bg-amber-400 hover:bg-amber-300 text-[#07090E] font-black text-xs md:text-sm uppercase tracking-wider shadow-lg shadow-amber-500/20 transition active:scale-95"
        >
          <span>{config?.button || 'Mandanos tu caso'}</span>
          <ChevronDown className="w-4 h-4" />
        </button>
        <p className="text-[11px] md:text-xs text-muted leading-relaxed">
          Lo único que hace falta es contarnos el tema. El resto, si querés. Podés escribirnos anónimamente.
        </p>
      </div>
    );
  }

  return (
    <form ref={caja} onSubmit={enviar} onFocus={() => evento('clic_consulta')} className="bg-card border border-line/5 rounded-3xl p-5 md:p-7 space-y-5">
      <fieldset className="space-y-3">
        <legend className="text-[13px] font-bold text-fg mb-3">¿Cómo preferís que lo tratemos?</legend>
        <div className="grid md:grid-cols-3 gap-2.5">
          {OPCIONES.map((o) => (
            <label
              key={o.id}
              className={`block cursor-pointer rounded-2xl border p-3.5 transition text-left ${
                tipo === o.id ? 'border-accent bg-accent/[0.07]' : 'border-line/10 bg-card2 hover:border-accent/50'
              }`}
            >
              <input type="radio" name="tipo" value={o.id} checked={tipo === o.id} onChange={() => setTipo(o.id)} className="sr-only" />
              <span className="flex items-center gap-2 text-[13px] font-bold text-fg">
                <span className={`w-[15px] h-[15px] rounded-full border-2 shrink-0 grid place-items-center ${tipo === o.id ? 'border-accent' : 'border-faint'}`}>
                  {tipo === o.id && <span className="w-[7px] h-[7px] rounded-full bg-accent" />}
                </span>
                {o.titulo}
              </span>
              <span className="block text-[11.5px] text-muted mt-1.5 leading-relaxed">{o.ayuda}</span>
            </label>
          ))}
        </div>
      </fieldset>

      <div className="space-y-3.5">
        <div>
          <label htmlFor="tema" className="block text-[12.5px] font-semibold text-fg mb-1.5">
            ¿Qué te está pasando, o qué te gustaría entender?
          </label>
          <input id="tema" name="tema" required maxLength={300} className={campo}
            placeholder="Ej.: heredamos con mis hermanos y no sabemos por dónde empezar" />
        </div>

        <div>
          <label htmlFor="detalle" className="block text-[12.5px] font-semibold text-fg mb-1.5">
            Si querés, contanos un poco más <span className={opcional}>(opcional)</span>
          </label>
          <textarea id="detalle" name="detalle" rows={4} maxLength={4000} className={`${campo} resize-y`}
            placeholder="Como te salga. Cuanto más nos cuentes, mejor te lo podemos contestar." />
        </div>

        {!anonima && (
          <>
            <div>
              <label htmlFor="nombre" className="block text-[12.5px] font-semibold text-fg mb-1.5">
                Cómo querés que te llamemos <span className={opcional}>(opcional)</span>
              </label>
              <input id="nombre" name="nombre" maxLength={120} className={campo} placeholder="Tu nombre o un apodo" />
            </div>

            <div>
              <p className="text-[13px] font-bold text-fg mb-2">
                {privada ? '¿Por dónde te contestamos? ' : '¿Querés que te contestemos? '}
                {/* Ojo: acá el texto cambia de sentido. En la privada NO es opcional —hace falta
                    un contacto— así que ése se deja en gris; el naranja es sólo para lo que
                    de verdad se puede saltear. */}
                <span className={privada ? 'text-faint font-medium' : opcional}>
                  {privada ? 'Dejanos al menos uno.' : 'Opcional: dejanos mail o WhatsApp.'}
                </span>
              </p>
              <div className="grid md:grid-cols-2 gap-3.5">
                <div>
                  <label htmlFor="email" className="block text-[12.5px] font-semibold text-fg mb-1.5">Mail</label>
                  <input id="email" name="email" type="email" maxLength={200} className={campo} placeholder="tunombre@mail.com" />
                </div>
                <div>
                  <label htmlFor="telefono" className="block text-[12.5px] font-semibold text-fg mb-1.5">WhatsApp o teléfono</label>
                  {/* El país va adelante y se ve: así la persona entiende el formato de un
                      vistazo, y quien escribe desde afuera puede cambiarlo. Arranca en
                      Argentina, que es de donde va a venir casi todo. */}
                  <div className="flex gap-2">
                    <select
                      name="pais"
                      aria-label="País"
                      value={pais}
                      onChange={(e) => setPais(e.target.value)}
                      className={`${campoSinAncho} w-[108px] shrink-0 px-2.5`}
                    >
                      {PAISES.map((p) => (
                        <option key={p.codigo} value={p.codigo}>
                          {p.bandera} +{p.codigo}
                        </option>
                      ))}
                    </select>
                    <input
                      id="telefono"
                      name="telefono"
                      /* `tel` es lo que hace que en el celular salga el teclado de números.
                         Antes era un campo de texto común y aparecía el de letras. */
                      type="tel"
                      inputMode="tel"
                      maxLength={30}
                      className={`${campoSinAncho} flex-1 min-w-0`}
                      placeholder={ejemploDelPais}
                    />
                  </div>
                </div>
              </div>
              <p className="text-[11.5px] text-muted mt-2 leading-relaxed">
                Lo usamos solo para contestarte esto. No te agregamos a ninguna lista ni te llamamos para ofrecerte nada.
              </p>
            </div>

            <div>
              <label htmlFor="zona" className="block text-[12.5px] font-semibold text-fg mb-1.5">
                Zona o barrio <span className={opcional}>(opcional)</span>
              </label>
              <input id="zona" name="zona" maxLength={120} className={campo} placeholder="Belgrano, Pilar, Vicente López…" />
            </div>
          </>
        )}

        {/* 🔴 El permiso también en la ANÓNIMA (Vic, 11-10-2026). Antes sólo aparecía en
            «háblenlo en el programa», y eso dejaba a la anónima en un callejón sin salida: no
            se la puede contestar —no hay datos— y tampoco había permiso para contar el caso,
            así que lo único que se podía hacer con ella era leerla. Justo las consultas más
            difíciles de conseguir, y las más valiosas para el programa, quedaban inutilizables.

            En la anónima el texto no promete «sin tu nombre» porque no hay nombre que ocultar:
            prometer algo que ya es imposible suena a cláusula, no a cuidado. */}
        {!privada && (
          <label className="flex gap-2.5 items-start text-[12.5px] text-soft leading-relaxed cursor-pointer">
            <input type="checkbox" name="permiso_uso" className="mt-0.5 w-4 h-4 accent-amber-500 shrink-0" />
            <span>
              {anonima
                ? 'Si les sirve, pueden contar mi caso en el programa.'
                : 'Si les sirve, pueden contar mi caso en el programa — sin mi nombre ni mi dirección.'}
            </span>
          </label>
        )}
      </div>

      {anonima && (
        <div className="bg-inset border border-dashed border-line/15 rounded-xl px-3.5 py-3 text-[12px] text-muted leading-relaxed flex gap-2.5">
          <ShieldCheck size={16} className="text-accent shrink-0 mt-0.5" />
          <span>
            <b className="text-accent">Anónimo de verdad:</b> no te pedimos nombre ni mail, y tampoco guardamos de dónde
            llegaste. Queda solo lo que escribas. Si querés que te contestemos, elegí la opción del medio.
          </span>
        </div>
      )}

      {/* Trampa para robots: invisible para las personas, no la completa nadie. */}
      <input type="text" name="web" tabIndex={-1} autoComplete="off" aria-hidden="true"
        className="absolute opacity-0 w-0 h-0 pointer-events-none" />

      {/* Turnstile: no pide nada, se resuelve solo. El script, al cargar, busca este div por su
          clase y le mete adentro un campo oculto `cf-turnstile-response` que `enviar()` ya lee. */}
      {TURNSTILE_SITE_KEY && (
        <>
          <Script src="https://challenges.cloudflare.com/turnstile/v0/api.js" strategy="afterInteractive" async defer />
          <div className="cf-turnstile" data-sitekey={TURNSTILE_SITE_KEY} data-theme="auto" />
        </>
      )}

      {error && <p className="text-[12.5px] text-red-400 font-semibold">{error}</p>}

      <button type="submit" disabled={enviando}
        className="w-full py-3.5 rounded-2xl bg-accent text-[#10131a] dark:text-[#10131a] text-sm font-extrabold flex items-center justify-center gap-2 disabled:opacity-60 transition hover:brightness-110">
        {enviando ? <><Loader2 size={16} className="animate-spin" /> Enviando…</> : <><Send size={16} /> {config?.button || 'Mandanos tu caso'}</>}
      </button>

      <p className="text-[11.5px] text-faint text-center leading-relaxed">
        Lo leemos nosotros dos, no hay nadie más atrás. No lo compartimos con nadie y no te vamos a escribir para
        ofrecerte nada.{' '}
        <a href="/privacidad" className="underline hover:text-accent transition">Qué hacemos con tus datos</a>.
      </p>
    </form>
  );
}
