import React, { useCallback, useEffect, useMemo, useState } from 'react';
import { Star, Trash2, RotateCcw, Download, LogOut, Loader2, MessageSquare, Phone, Mail, Send, AlarmClock, Lock } from 'lucide-react';
import { supabase, hayConfiguracion, entrarConGoogle, salir } from './lib/supabase';
import { descargarExcel, Fecha } from './lib/excel';
import { enlaceWhatsApp } from '../lib/telefono';

/* 🔴 DESDE QUÉ CUENTA SE CONTESTA (Vic, 11-10-2026: «debería enviarse desde esa»).

   Antes el botón era un `mailto:` pelado: abría el programa de correo de la Mac con la
   cuenta que ese programa tuviera por defecto. O sea que la respuesta a una persona podía
   salir desde la dirección personal de Vic sin que nada lo avisara — y `mailto:` no permite
   fijar el remitente, no es cuestión de agregarle un parámetro.

   Ahora abre el redactor de Gmail de ESTA cuenta. Si la sesión está abierta, escribe desde
   ella; si no, Gmail pide entrar, que es lo correcto: mejor un paso más que mandar el
   mensaje desde la cuenta equivocada. */
const CUENTA_DEL_PODCAST = 'detrasdelcartelpodcast@gmail.com';

function redactarEnGmail(destino, asunto) {
  const para = encodeURIComponent(String(destino).split('?')[0]);
  return (
    `https://mail.google.com/mail/u/${encodeURIComponent(CUENTA_DEL_PODCAST)}/` +
    `?view=cm&fs=1&to=${para}&su=${encodeURIComponent(asunto)}`
  );
}
import ThemeToggle from './ThemeToggle';
import { useTheme } from './theme';

/* ==========================================================================
   /consultas — EL BUZÓN

   Pantalla privada. Quien la abra ve un botón de entrar. Si entra con una
   cuenta que NO está en la tabla `autorizados`, se le dice claramente que esa
   cuenta no tiene acceso: antes veía el buzón vacío y parecía que no había
   consultas (Vic, 27-09). La comprobación se le hace a la BASE, no a una lista
   escrita en el navegador, y aunque alguien la saltee no hay nada que ver: RLS
   no le entrega ninguna fila.

   NO se indexa (ver el efecto de más abajo, public/robots.txt y vercel.json).
========================================================================== */

const ETIQUETAS = ['Precio', 'Comisiones', 'Herencia', 'Divorcio', 'Papeles', 'Inversión', 'Alquiler', 'Publicación'];

const PASOS = [
  { id: 'contestar_mail', texto: 'Contestar por mail' },
  { id: 'llamar_whatsapp', texto: 'Llamar / WhatsApp' },
  { id: 'desarrollar_episodio', texto: 'Desarrollar episodio' },
  { id: 'esperando_respuesta', texto: 'Esperando respuesta de él' },
];

const DESENLACES = [
  { id: 'episodio', texto: 'Salió en el episodio' },
  { id: 'respondida', texto: 'Respondida' },
  { id: 'descartada', texto: 'Descartada' },
  { id: 'duplicada', texto: 'Duplicada de otra' },
];

/* Los dos entran con la MISMA cuenta del proyecto, así que la base no tiene cómo saber quién
   es quién. Esto se elige a mano. No es para auditar: es para repartirse el trabajo y que no
   contesten los dos —o ninguno, cada uno suponiendo que el otro ya lo hizo—. */
const PERSONAS = [
  { id: 'vic', texto: 'Vic' },
  { id: 'daniel', texto: 'Dani' },
];

const ROTULO = { programa: 'PARA EL PROGRAMA', privado: 'PIDE RESPUESTA', anonimo: 'ANÓNIMA' };
const COLOR_TIPO = {
  programa: 'bg-sky-400/15 text-sky-400',
  privado: 'bg-red-400/15 text-red-400',
  anonimo: 'bg-slate-400/15 text-slate-400',
};

const num = (id) => '#' + String(id).padStart(4, '0');
const fechaHora = (iso) =>
  new Date(iso).toLocaleString('es-AR', { day: '2-digit', month: '2-digit', year: 'numeric', hour: '2-digit', minute: '2-digit' });

const chip = (activo) =>
  `px-3 py-1.5 rounded-full text-xs font-semibold border transition ${
    activo ? 'bg-accent/15 border-accent text-accent' : 'bg-card2 border-line/10 text-soft hover:border-accent/40'
  }`;

const controlito = 'bg-input text-fg border border-line/10 rounded-lg px-2.5 py-1.5 text-xs';

export default function Consultas() {
  const [theme, toggleTheme] = useTheme();
  const [sesion, setSesion] = useState(undefined); // undefined = averiguando
  const [consultas, setConsultas] = useState([]);
  const [cargando, setCargando] = useState(true);
  const [error, setError] = useState('');
  /* 🔴 UN FILTRO POR PREGUNTA, no uno solo (11-10-2026). Antes había un único `filtro` con
     nueve valores posibles y excluyentes entre sí: elegir "Piden respuesta" apagaba "Vencidas".
     Con pocas consultas no se notaba; con cincuenta, la pregunta real —«las privadas que están
     vencidas»— no se podía hacer. Ahora son cuatro preguntas distintas que se SUMAN. */
  const [fHacer, setFHacer] = useState('todo');     // qué hay que hacer: vencidas o próximo paso
  const [fEstado, setFEstado] = useState('abiertas'); // nuevas / en curso / cerradas
  const [fTipo, setFTipo] = useState('todos');      // privado / programa / anonimo
  const [fPrior, setFPrior] = useState(false);      // sólo las marcadas con estrella
  const [fQuien, setFQuien] = useState('todos');    // vic / daniel / sin_tomar
  const [fFin, setFFin] = useState('todos');        // cómo terminó
  const [fPermiso, setFPermiso] = useState('todos'); // si se puede contar al aire
  const [enPapelera, setEnPapelera] = useState(false);
  const [etiqueta, setEtiqueta] = useState(null);
  const [busca, setBusca] = useState('');
  const [abierta, setAbierta] = useState(null);
  const [elegidas, setElegidas] = useState(() => new Set());
  const [periodo, setPeriodo] = useState('todo');
  /* Las dos puntas del rango, cuando se elige «Entre fechas». Van aparte de `periodo`
     para que elegir «Últimos 7 días» y volver no borre lo que ya se había escrito. */
  const [desdeF, setDesdeF] = useState('');
  const [hastaF, setHastaF] = useState('');
  const [notas, setNotas] = useState({}); // { consulta_id: [anotaciones] }

  // Esta pantalla no se indexa nunca, ni cuando el resto del sitio se abra a Google.
  useEffect(() => {
    document.title = 'Buzón de consultas · Detrás del Cartel';
    const meta = document.createElement('meta');
    meta.name = 'robots';
    meta.content = 'noindex, nofollow, noarchive';
    document.head.appendChild(meta);
    return () => meta.remove();
  }, []);

  useEffect(() => {
    if (!hayConfiguracion) return setSesion(null);
    supabase.auth.getSession().then(({ data }) => setSesion(data.session ?? null));
    const { data } = supabase.auth.onAuthStateChange((_e, s) => setSesion(s ?? null));
    return () => data.subscription.unsubscribe();
  }, []);

  // Entrar con Google no alcanza: la dirección tiene que estar en `autorizados`.
  // Se le pregunta a la BASE (no a una lista escrita en el navegador): si no está,
  // la consulta devuelve cero filas y se muestra "esta cuenta no tiene acceso".
  // Antes, una cuenta ajena veía el buzón vacío y parecía que no había consultas.
  const [autorizado, setAutorizado] = useState(null); // null = averiguando

  useEffect(() => {
    if (!sesion) return setAutorizado(null);
    supabase
      .from('autorizados')
      .select('email')
      .limit(1)
      .then(({ data }) => setAutorizado((data ?? []).length > 0));
  }, [sesion]);

  const traer = useCallback(async () => {
    setCargando(true);
    const [{ data, error }, { data: anotaciones }] = await Promise.all([
      supabase.from('consultas').select('*').order('creado_en', { ascending: false }),
      supabase.from('consulta_notas').select('*').order('creado_en', { ascending: true }),
    ]);
    if (error) setError(error.message);
    setConsultas(data ?? []);
    // Agrupa las anotaciones por consulta para no consultar la base una vez por fila.
    const porConsulta = {};
    (anotaciones ?? []).forEach((n) => (porConsulta[n.consulta_id] = [...(porConsulta[n.consulta_id] || []), n]));
    setNotas(porConsulta);
    setCargando(false);
  }, []);

  async function anotar(consultaId, texto) {
    const { data, error } = await supabase
      .from('consulta_notas')
      .insert({ consulta_id: consultaId, texto, autor: sesion.user.email })
      .select()
      .single();
    if (error) return setError('No se pudo anotar: ' + error.message);
    setNotas((n) => ({ ...n, [consultaId]: [...(n[consultaId] || []), data] }));
    // Anotar algo significa que la consulta está en movimiento, PERO pasar a «en_curso»
    // exige tener un próximo paso (ver cambiarSituacion). Si todavía no lo tiene, se deja
    // en «nueva»: así no hay dos caminos para la misma regla (28-11-2026).
    const actual = consultas.find((c) => c.id === consultaId);
    if (actual?.situacion === 'nueva' && actual?.proximo_paso) {
      guardar(consultaId, { situacion: 'en_curso' });
    }
  }

  useEffect(() => {
    if (sesion && autorizado) traer();
  }, [sesion, autorizado, traer]);

  async function guardar(id, cambios) {
    setConsultas((cs) => cs.map((c) => (c.id === id ? { ...c, ...cambios } : c)));
    const { error } = await supabase.from('consultas').update(cambios).eq('id', id);
    if (error) {
      /* 🔴 El aviso de la columna recién creada. Después de agregar una columna, Supabase
         tarda unos segundos en enterarse y rechaza lo que la usa. No está roto: hay que
         esperar. Se dice, porque el mensaje crudo —«schema cache»— no se entiende. */
      const recienCreada = /schema cache|Could not find the/i.test(error.message);
      setError(
        recienCreada
          ? 'Todavía no se puede guardar ese campo: la base acaba de cambiar y tarda unos segundos en enterarse. Probá de nuevo en un momento.'
          : 'No se pudo guardar: ' + error.message
      );
      traer();
    } else {
      /* 🔴 Y se borra al primer guardado que SÍ funciona. Antes no se borraba nunca: una
         falla de hace media hora quedaba en pantalla y parecía que nada andaba, aunque todo
         se estuviera guardando bien. Le pasó a Vic el 11-10-2026. */
      setError('');
    }
  }

  const vivas = useMemo(() => consultas.filter((c) => !c.borrada), [consultas]);

  const cuenta = useMemo(() => {
    const t = {};
    vivas.forEach((c) => (c.etiquetas || []).forEach((e) => (t[e] = (t[e] || 0) + 1)));
    return t;
  }, [vivas]);

  /* Argentina no tiene horario de verano: UTC-3 es fijo, así que restar 3 horas antes de
     cortar la fecha da el día de Buenos Aires sin depender de en qué huso corra el servidor
     o el navegador. Sin esto, desde las 21:00 ART el día ya cambió en UTC (28-11-2026). */
  const diaArgentina = (fecha) => new Date(new Date(fecha).getTime() - 3 * 3600_000).toISOString().slice(0, 10);

  // "Vencida": me comprometí a hacer algo para una fecha que ya pasó y sigue abierta.
  const hoy = diaArgentina(new Date());
  const estaVencida = (c) => c.recordar_el && c.recordar_el <= hoy && c.situacion !== 'cerrada' && !c.borrada;

  const visibles = useMemo(() => {
    const texto = busca.trim().toLowerCase();
    const dias = { '7dias': 7, '30dias': 30 }[periodo];
    const corte = dias ? Date.now() - dias * 86400000 : null;

    return consultas.filter((c) => {
      if (Boolean(c.borrada) !== enPapelera) return false;
      if (corte && new Date(c.creado_en).getTime() < corte) return false;
      /* El rango se compara por día (los primeros 10 caracteres de la fecha), no por hora:
         si uno pone «hasta el 11» espera que entren las del 11, no las anteriores a las 00:00
         del 11. Cada punta es opcional: se puede poner sólo «desde» o sólo «hasta». */
      if (periodo === 'rango') {
        const dia = diaArgentina(c.creado_en);
        if (desdeF && dia < desdeF) return false;
        if (hastaF && dia > hastaF) return false;
      }

      // ── qué hay que hacer ──
      if (fHacer === 'vencidas' && !estaVencida(c)) return false;
      if (fHacer === 'sin_definir' && (c.proximo_paso || c.situacion === 'cerrada')) return false;
      if (fHacer.startsWith('paso:') && c.proximo_paso !== fHacer.slice(5)) return false;

      // ── estado ──
      if (fEstado === 'abiertas' && c.situacion === 'cerrada') return false;
      if (fEstado === 'nuevas' && c.situacion !== 'nueva') return false;
      if (fEstado === 'en_curso' && c.situacion !== 'en_curso') return false;
      if (fEstado === 'cerradas' && c.situacion !== 'cerrada') return false;

      // ── tipo ──
      if (fTipo !== 'todos' && c.tipo !== fTipo) return false;

      if (fFin !== 'todos' && c.desenlace !== fFin) return false;
      /* «Puedo contarlo» mira el permiso que dio la persona al escribir. Las privadas no
         entran nunca: dijeron que no sale al aire, y el campo está en false justamente por
         eso (lo fuerza el servidor). Incluirlas acá sería contradecir lo que se les prometió. */
      if (fPermiso === 'si' && (!c.permiso_uso || c.tipo === 'privado')) return false;
      if (fPermiso === 'no' && c.permiso_uso && c.tipo !== 'privado') return false;
      if (fQuien === 'sin_tomar' && c.atendida_por) return false;
      if (['vic', 'daniel'].includes(fQuien) && c.atendida_por !== fQuien) return false;
      if (fPrior && !c.prioritaria) return false;
      if (etiqueta && !(c.etiquetas || []).includes(etiqueta)) return false;
      if (!texto) return true;
      const anotaciones = (notas[c.id] || []).map((n) => n.texto).join(' ');
      return [c.tema, c.detalle, c.nombre, c.zona, anotaciones].join(' ').toLowerCase().includes(texto);
    });
  }, [consultas, fHacer, fEstado, fTipo, fPrior, fQuien, fFin, fPermiso, etiqueta, busca, enPapelera, periodo, desdeF, hastaF, notas, hoy]);

  const temaTop = Object.entries(cuenta).sort((a, b) => b[1] - a[1])[0];
  const esperando = vivas.filter((c) => c.tipo === 'privado' && c.situacion !== 'cerrada').length;
  const sinAccionar = vivas.filter((c) => c.situacion === 'nueva').length;

  /* Cuántas caen en cada opción de cada menú. Va al lado de cada una: así se ve dónde está el
     trabajo sin tener que probar filtro por filtro. Se cuenta sobre las que NO están en la
     papelera y respetando el período elegido, para que el número no mienta. */
  const abiertas = vivas.filter((c) => c.situacion !== 'cerrada');
  const cuantas = {
    vencidas: vivas.filter(estaVencida).length,
    sin_definir: abiertas.filter((c) => !c.proximo_paso).length,
    pasos: Object.fromEntries(PASOS.map((p) => [p.id, abiertas.filter((c) => c.proximo_paso === p.id).length])),
    nuevas: sinAccionar,
    en_curso: vivas.filter((c) => c.situacion === 'en_curso').length,
    cerradas: vivas.filter((c) => c.situacion === 'cerrada').length,
    abiertas: abiertas.length,
    tipos: { privado: 0, programa: 0, anonimo: 0 },
    prioritarias: vivas.filter((c) => c.prioritaria).length,
    fin: Object.fromEntries(DESENLACES.map((d) => [d.id, vivas.filter((c) => c.desenlace === d.id).length])),
    puedoContar: vivas.filter((c) => c.permiso_uso && c.tipo !== 'privado').length,
    quien: {
      vic: vivas.filter((c) => c.atendida_por === 'vic').length,
      daniel: vivas.filter((c) => c.atendida_por === 'daniel').length,
      sin_tomar: abiertas.filter((c) => !c.atendida_por).length,
    },
    papelera: consultas.length - vivas.length,
  };
  vivas.forEach((c) => { if (cuantas.tipos[c.tipo] !== undefined) cuantas.tipos[c.tipo]++; });

  const sinFiltros =
    fHacer === 'todo' && fEstado === 'abiertas' && fTipo === 'todos' && !fPrior && fQuien === 'todos' && fFin === 'todos' && fPermiso === 'todos' &&
    !enPapelera && !etiqueta && periodo === 'todo' && !busca.trim();

  function limpiarFiltros() {
    setFHacer('todo'); setFEstado('abiertas'); setFTipo('todos'); setFPrior(false); setFQuien('todos'); setFFin('todos'); setFPermiso('todos');
    setEnPapelera(false); setEtiqueta(null); setPeriodo('todo'); setDesdeF(''); setHastaF(''); setBusca('');
    setElegidas(new Set());
  }
  const vencidas = vivas.filter(estaVencida).length;

  function alternarElegida(id) {
    setElegidas((s) => {
      const n = new Set(s);
      n.has(id) ? n.delete(id) : n.add(id);
      return n;
    });
  }

  async function moverPapelera() {
    const afectadas = consultas.filter((c) => elegidas.has(c.id));
    const detalle = afectadas.map((c) => `${num(c.id)} — ${c.tema}`).join('\n');
    const pregunta = enPapelera
      ? `¿Traer de vuelta ${afectadas.length === 1 ? 'esta consulta' : 'estas consultas'}?\n\n${detalle}`
      : `Se van a la papelera (no se borran: se pueden recuperar):\n\n${detalle}`;
    if (!window.confirm(pregunta)) return;
    await Promise.all(afectadas.map((c) => guardar(c.id, { borrada: !enPapelera })));
    setElegidas(new Set());
  }

  /* 🔴 LA EXPORTACIÓN SE ARMA SOLA (11-10-2026, pedido de Vic: «dejalo automatizado para que
     los campos se agreguen automáticamente al Excel»).

     Antes la lista de columnas estaba escrita a mano. Cada vez que se agregaba un campo a la
     base había que acordarse de sumarlo acá, y no se acordaba nadie: al revisarlo faltaban
     SEIS, entre ellos `origen` —que se guarda al recibir la consulta y no se veía en ninguna
     pantalla—, el número de episodio y de cuál es duplicada.

     Ahora funciona al revés: se recorren los campos que REALMENTE traen las consultas. Los que
     están en COLUMNAS salen con su nombre lindo y su traducción; los que no, salen igual al
     final, con el nombre crudo de la base. O sea que una columna nueva aparece en el Excel sin
     tocar este archivo, y cuando alguien quiera ponerle un nombre decente, lo agrega acá. */
  const COLUMNAS = [
    ['id', 'Nº', 8, (v) => num(v)],
    /* Fechas de verdad y sin hora (Vic, 11-10-2026). La hora no se usa para filtrar y
       ensuciaba la columna; y como FECHA, Excel las ordena bien. */
    ['creado_en', 'Fecha', 12, (v) => new Fecha(v)],
    ['tipo', 'Tipo', 17, (v) => ROTULO[v] || v],
    ['atendida_por', 'Quién la atiende', 15, (v) => PERSONAS.find((x) => x.id === v)?.texto || ''],
    ['situacion', 'Situación', 13, (v) => ({ nueva: 'Sin abrir', en_curso: 'En curso', cerrada: 'Cerrada' }[v] || v)],
    ['prioritaria', 'Prioritaria', 11, (v) => (v ? 'Sí' : '')],
    ['_vencida', 'Vencida', 10, null],
    ['borrada', 'En la papelera', 13, (v) => (v ? 'Sí' : '')],
    ['etiquetas', 'Temas', 22, (v) => (v || []).join(', ')],
    ['proximo_paso', 'Próximo paso', 22, (v) => PASOS.find((x) => x.id === v)?.texto || ''],
    ['recordar_el', 'Recordar', 12, (v) => (v ? new Fecha(v) : '')],
    ['desenlace', 'Cómo terminó', 18, (v) => DESENLACES.find((x) => x.id === v)?.texto || ''],
    ['episodio', 'Nº de episodio', 13, null],
    ['duplicada_de', 'Duplicada de', 12, (v) => (v ? num(v) : '')],
    ['tema', 'Consulta', 46, null],
    ['detalle', 'Detalle', 60, null],
    ['nombre', 'Nombre', 16, null],
    ['email', 'Mail', 24, null],
    ['telefono', 'Teléfono', 18, null],
    ['zona', 'Zona', 16, null],
    ['permiso_uso', 'Permiso para contarlo', 20, null], // se arma abajo: depende del tipo
    ['origen', 'De dónde llegó', 20, null],
    ['actualizado_en', 'Última modificación', 14, (v) => (v ? new Fecha(v) : '')],
    ['_anotaciones', 'Anotaciones', 60, null],
  ];

  function exportar() {
    // Campos que traen las consultas y que NADIE declaró arriba: van al final igual.
    const declarados = new Set(COLUMNAS.map(([k]) => k));
    const sueltos = [...new Set(consultas.flatMap((c) => Object.keys(c)))]
      .filter((k) => !declarados.has(k))
      .sort();

    const permiso = (c) =>
      c.tipo === 'privado' ? 'no corresponde'
        : !c.permiso_uso ? 'no'
          : c.tipo === 'anonimo' ? 'sí (es anónima: no hay nombre que ocultar)'
            : 'sí, sin nombre';

    const valor = (c, campo, formato) => {
      if (campo === '_vencida') return estaVencida(c) ? 'Sí' : '';
      if (campo === '_anotaciones') {
        return (notas[c.id] || []).map((n) => `${fechaHora(n.creado_en)} · ${n.autor}: ${n.texto}`).join('\n');
      }
      if (campo === 'permiso_uso') return permiso(c);
      const v = c[campo];
      if (formato) return formato(v);
      if (v === null || v === undefined) return '';
      return typeof v === 'object' ? JSON.stringify(v) : v;
    };

    descargarExcel({
      nombreArchivo: `consultas-detras-del-cartel-${diaArgentina(new Date())}.xlsx`,
      columnas: [...COLUMNAS.map(([, titulo, ancho]) => [titulo, ancho]), ...sueltos.map((k) => [k, 18])],
      // Van TODAS, incluidas las de la papelera: para eso está la columna que las distingue.
      filas: consultas.map((c) => [
        ...COLUMNAS.map(([campo, , , formato]) => valor(c, campo, formato)),
        ...sueltos.map((k) => valor(c, k, null)),
      ]),
    });
  }

  /* ── Pantallas ─────────────────────────────────────────────────────────── */

  if (!hayConfiguracion) {
    return (
      <Marco>
        <p className="text-sm text-muted">Falta configurar Supabase (revisá el archivo <code>.env.local</code>).</p>
      </Marco>
    );
  }

  if (sesion === undefined) {
    return (
      <Marco>
        <Loader2 className="animate-spin text-accent mx-auto" />
      </Marco>
    );
  }

  if (!sesion) {
    return (
      <Marco>
        <div className="text-center space-y-4">
          <MessageSquare className="w-8 h-8 text-accent mx-auto" />
          <div>
            <h1 className="text-lg font-black text-fg">Buzón de consultas</h1>
            <p className="text-xs text-muted mt-1">Detrás del Cartel</p>
          </div>
          <button
            onClick={entrarConGoogle}
            className="inline-flex items-center gap-2.5 bg-white text-[#1f2937] border border-[#dadce0] rounded-xl px-5 py-3 text-sm font-semibold hover:brightness-95 transition"
          >
            <svg width="17" height="17" viewBox="0 0 48 48" aria-hidden="true">
              <path fill="#EA4335" d="M24 9.5c3.54 0 6.71 1.22 9.21 3.6l6.85-6.85C35.9 2.38 30.47 0 24 0 14.62 0 6.51 5.38 2.56 13.22l7.98 6.19C12.43 13.72 17.74 9.5 24 9.5z" />
              <path fill="#4285F4" d="M46.98 24.55c0-1.57-.15-3.09-.38-4.55H24v9.02h12.94c-.58 2.96-2.26 5.48-4.78 7.18l7.73 6c4.51-4.18 7.09-10.36 7.09-17.65z" />
              <path fill="#FBBC05" d="M10.53 28.59c-.48-1.45-.76-2.99-.76-4.59s.27-3.14.76-4.59l-7.98-6.19C.92 16.46 0 20.12 0 24c0 3.88.92 7.54 2.56 10.78l7.97-6.19z" />
              <path fill="#34A853" d="M24 48c6.48 0 11.93-2.13 15.89-5.81l-7.73-6c-2.15 1.45-4.92 2.3-8.16 2.3-6.26 0-11.57-4.22-13.47-9.91l-7.98 6.19C6.51 42.62 14.62 48 24 48z" />
            </svg>
            Entrar con Google
          </button>
          <p className="text-[11.5px] text-muted leading-relaxed">
            Solo entran las direcciones autorizadas.
            <br />
            Si entrás con otra cuenta, la lista te va a aparecer vacía.
          </p>
        </div>
      </Marco>
    );
  }

  if (autorizado === null) {
    return (
      <Marco>
        <Loader2 className="animate-spin text-accent mx-auto" />
      </Marco>
    );
  }

  if (autorizado === false) {
    return (
      <Marco>
        <div className="text-center space-y-4">
          <div className="w-11 h-11 rounded-full bg-red-500/15 text-red-400 grid place-items-center mx-auto">
            <Lock size={20} />
          </div>
          <div>
            <h1 className="text-base font-black text-fg">Esta cuenta no tiene acceso</h1>
            <p className="text-[12.5px] text-muted mt-2 leading-relaxed">
              Entraste con <b className="text-soft">{sesion.user.email}</b>, que no está habilitada para ver el buzón.
            </p>
          </div>
          <button
            onClick={salir}
            className="inline-flex items-center gap-2 bg-card2 border border-line/10 rounded-xl px-4 py-2.5 text-xs font-semibold hover:border-accent/40 transition"
          >
            <LogOut size={13} /> Salir y probar con otra cuenta
          </button>
        </div>
      </Marco>
    );
  }

  return (
    <div className="min-h-screen bg-page text-fg">
      <div className="max-w-5xl mx-auto px-4 py-6 md:py-9">
        <header className="flex flex-wrap gap-3 items-center justify-between mb-5">
          <div>
            <h1 className="text-lg font-black">Buzón de consultas</h1>
            <p className="text-[11.5px] text-muted mt-0.5">
              {sesion.user.email} ·{' '}
              <button onClick={salir} className="text-accent hover:underline inline-flex items-center gap-1">
                <LogOut size={11} /> salir
              </button>
            </p>
          </div>
          <div className="flex gap-2 items-center">
            <button onClick={exportar} className="inline-flex items-center gap-1.5 bg-card2 border border-line/10 rounded-xl px-3.5 py-2 text-xs font-semibold hover:border-accent/40 transition">
              <Download size={14} /> Exportar a Excel
            </button>
            <ThemeToggle theme={theme} onToggle={toggleTheme} />
          </div>
        </header>

        {/* Los cuatro tableros quedan como estaban: sólo informan (Vic, 11-10-2026).
            Se probó hacerlos clickeables y se volvió atrás: el número de «Sin abrir» cuenta
            `situacion = nueva`, que no cambia al abrir la consulta sino al ponerle un estado,
            así que como FILTRO prometía algo que el dato no sabe. Para filtrar están los
            menús de abajo, donde cada opción dice exactamente qué mira. */}
        <div className="grid grid-cols-2 md:grid-cols-4 gap-2.5 mb-4">
          <Ficha valor={esperando} texto="Esperando respuesta" alerta />
          <Ficha valor={sinAccionar} texto="Sin abrir" />
          <Ficha valor={temaTop ? `${temaTop[0]} (${temaTop[1]})` : '—'} texto="Tema más pedido" chico />
          <Ficha valor={vivas.length} texto="Recibidas en total" />
        </div>

        {/* 🔴 CUATRO MENÚS EN UNA LÍNEA, en vez de nueve botones en dos renglones
            (Vic, 11-10-2026). Dos problemas tenía lo anterior, y el segundo era el grave:

            1. Los nueve botones respondían a CINCO preguntas distintas mezcladas, sin decir
               cuál. «Vencidas» mira una fecha, «Anónimas» mira el tipo, «Cerradas» mira el
               estado: todo junto y sin rótulo.
            2. Eran EXCLUYENTES. Elegir «Piden respuesta» apagaba «Vencidas». Con dos consultas
               no se nota; con cincuenta, la pregunta que uno se hace —«las privadas que están
               vencidas»— no se podía hacer.

            Ahora cada menú es una pregunta, se elige una opción por menú y los menús SE SUMAN.
            Horizontal y no apilado por pedido de Vic: cuatro renglones de botones se comían la
            pantalla antes de mostrar una sola consulta, y en el celular era peor.

            El número al lado de cada opción dice dónde está el trabajo sin tener que probar
            filtro por filtro. */}
        <div className="flex flex-wrap gap-2 items-center mb-3">
          <input
            type="search"
            value={busca}
            onChange={(e) => setBusca(e.target.value)}
            placeholder="Buscar por tema, nombre o texto…"
            className="flex-1 min-w-[180px] bg-input text-fg border border-line/10 rounded-xl px-3 py-2 text-[13px] placeholder:text-faint focus:outline-none focus:border-accent"
          />

          <Menu titulo="Qué hacer" valor={fHacer} onChange={setFHacer} activo={fHacer !== 'todo'} opciones={[
            ['todo', 'Todas'],
            ['vencidas', `⏰ Vencidas (${cuantas.vencidas})`],
            ...PASOS.map((p) => [`paso:${p.id}`, `${p.texto} (${cuantas.pasos[p.id]})`]),
            ['sin_definir', `Sin próximo paso (${cuantas.sin_definir})`],
          ]} />

          <Menu titulo="Estado" valor={fEstado} onChange={setFEstado} activo={fEstado !== 'abiertas'} opciones={[
            ['abiertas', `Abiertas (${cuantas.abiertas})`],
            ['nuevas', `Sin abrir (${cuantas.nuevas})`],
            ['en_curso', `En curso (${cuantas.en_curso})`],
            ['cerradas', `Cerradas (${cuantas.cerradas})`],
            ['todas', 'Todas'],
          ]} />

          <Menu titulo="Tipo" valor={fTipo} onChange={setFTipo} activo={fTipo !== 'todos'} opciones={[
            ['todos', 'Todas'],
            ['privado', `Piden respuesta (${cuantas.tipos.privado})`],
            ['programa', `Para el programa (${cuantas.tipos.programa})`],
            ['anonimo', `Anónimas (${cuantas.tipos.anonimo})`],
          ]} />

          <Menu titulo="Quién" valor={fQuien} onChange={setFQuien} activo={fQuien !== 'todos'} opciones={[
            ['todos', 'Todas'],
            ['sin_tomar', `Sin tomar (${cuantas.quien.sin_tomar})`],
            ...PERSONAS.map((x) => [x.id, `${x.texto} (${cuantas.quien[x.id]})`]),
          ]} />

          {/* «Cómo terminó» es la pregunta de la revisión: hoy se podían pedir las cerradas,
              pero no distinguir las que salieron al aire de las que se descartaron. */}
          <Menu titulo="Cómo terminó" valor={fFin} onChange={(v) => { setFFin(v); if (v !== 'todos') setFEstado('cerradas'); }}
            activo={fFin !== 'todos'} opciones={[
              ['todos', 'Todas'],
              ...DESENLACES.map((d) => [d.id, `${d.texto} (${cuantas.fin[d.id]})`]),
            ]} />

          {/* «Puedo contarlo» es la pregunta de armar un episodio: cuáles puedo usar. El dato
              lo da la persona al escribir y no se podía filtrar. */}
          <Menu titulo="Puedo contarlo" valor={fPermiso} onChange={setFPermiso} activo={fPermiso !== 'todos'}
            opciones={[
              ['todos', 'Todas'],
              ['si', `Sí, puedo contarlo (${cuantas.puedoContar})`],
              ['no', 'No puedo'],
            ]} />

          <Menu titulo="Llegó" valor={periodo} onChange={setPeriodo} activo={periodo !== 'todo'} opciones={[
            ['todo', 'Todas'],
            ['7dias', 'Últimos 7 días'],
            ['30dias', 'Último mes'],
            ['rango', 'Entre fechas…'],
          ]} />

          {/* Las dos puntas aparecen sólo al elegir «Entre fechas»: ocupar la línea con dos
              casilleros que casi nunca se usan era peor que el menú de atajos. Cualquiera de
              las dos puede quedar vacía (sólo desde, o sólo hasta). */}
          {periodo === 'rango' && (
            <span className="inline-flex items-center gap-1.5 bg-accent/10 border border-accent/40 rounded-full px-2.5 py-1">
              <input type="date" value={desdeF} onChange={(e) => setDesdeF(e.target.value)}
                aria-label="Desde" max={hastaF || undefined}
                className="bg-transparent text-accent text-xs font-semibold outline-none" />
              <span className="text-accent/60 text-xs">→</span>
              <input type="date" value={hastaF} onChange={(e) => setHastaF(e.target.value)}
                aria-label="Hasta" min={desdeF || undefined}
                className="bg-transparent text-accent text-xs font-semibold outline-none" />
            </span>
          )}

          <button onClick={() => setFPrior(!fPrior)} title="Sólo las marcadas con estrella"
            className={chip(fPrior)}>★ {cuantas.prioritarias}</button>
          <button onClick={() => { setEnPapelera(!enPapelera); setElegidas(new Set()); }}
            title="Papelera" className={chip(enPapelera)}>🗑 {cuantas.papelera}</button>
        </div>

        {/* La línea que dice qué está filtrado. Sin esto, con un filtro puesto y olvidado
            parece que no hay consultas, y uno cree que se perdieron. */}
        <div className="flex flex-wrap gap-2 items-center mb-3 text-[12px]">
          <span className="text-muted">
            Mostrando <b className="text-fg">{visibles.length}</b> de {enPapelera ? cuantas.papelera : vivas.length}
          </span>
          {!sinFiltros && (
            <>
              <span className="text-faint">·</span>
              <button onClick={limpiarFiltros} className="text-accent font-semibold hover:underline">
                Limpiar todo
              </button>
            </>
          )}
        </div>

        {Object.keys(cuenta).length > 0 && (
          <div className="flex flex-wrap gap-2 items-center mb-3">
            <span className="text-[11px] text-muted font-semibold">TEMAS:</span>
            {Object.entries(cuenta).sort((a, b) => b[1] - a[1]).map(([e, n]) => (
              <button key={e} onClick={() => setEtiqueta(etiqueta === e ? null : e)} className={chip(etiqueta === e)}>
                {e} <b className="opacity-60">{n}</b>
              </button>
            ))}
          </div>
        )}

        {elegidas.size > 0 && (
          <div className="flex flex-wrap gap-3 items-center justify-between bg-accent/10 border border-accent/35 rounded-xl px-4 py-2.5 mb-3 text-[12.5px] font-semibold">
            <span>{elegidas.size} {elegidas.size === 1 ? 'consulta elegida' : 'consultas elegidas'}</span>
            <div className="flex gap-2">
              <button onClick={() => setElegidas(new Set())} className={chip(false)}>Quitar la selección</button>
              <button onClick={moverPapelera} className="px-3 py-1.5 rounded-full text-xs font-semibold border bg-red-500/15 border-red-500/50 text-red-400">
                {enPapelera ? <><RotateCcw size={12} className="inline mr-1" />Restaurar las elegidas</> : <><Trash2 size={12} className="inline mr-1" />Mandar a la papelera</>}
              </button>
            </div>
          </div>
        )}

        {error && <p className="text-xs text-red-400 mb-3">{error}</p>}
        {cargando && <Loader2 className="animate-spin text-accent" />}

        {!cargando && visibles.length === 0 && (
          <p className="text-[13px] text-muted py-6">
            {consultas.length === 0
              ? 'Todavía no llegó ninguna consulta. Cuando alguien escriba desde la web, aparece acá.'
              : 'No hay consultas con ese filtro.'}
          </p>
        )}

        <div className="space-y-2.5">
          {visibles.map((c) => (
            <Fila
              key={c.id}
              c={c}
              abierta={abierta === c.id}
              elegida={elegidas.has(c.id)}
              onAbrir={() => setAbierta(abierta === c.id ? null : c.id)}
              onElegir={() => alternarElegida(c.id)}
              onGuardar={(cambios) => guardar(c.id, cambios)}
              anotaciones={notas[c.id] || []}
              onAnotar={(texto) => anotar(c.id, texto)}
              vencida={estaVencida(c)}
            />
          ))}
        </div>
      </div>
    </div>
  );
}

/* ── Piezas ─────────────────────────────────────────────────────────────── */

function Marco({ children }) {
  return (
    <div className="min-h-screen bg-page text-fg grid place-items-center px-4">
      <div className="bg-card border border-line/8 rounded-3xl p-8 w-full max-w-sm shadow-2xl">{children}</div>
    </div>
  );
}

/* Un menú = una pregunta. Se ve el título mientras no hay nada elegido, y la opción elegida
   cuando sí, para que de un vistazo se sepa qué está filtrado sin abrirlo. */
function Menu({ titulo, valor, onChange, opciones, activo }) {
  const elegida = opciones.find(([id]) => id === valor);
  return (
    <label className="relative inline-flex items-center">
      <select
        value={valor}
        onChange={(e) => onChange(e.target.value)}
        aria-label={titulo}
        className={`appearance-none rounded-full border pl-3 pr-7 py-2 text-xs font-semibold cursor-pointer transition
          ${activo ? 'bg-accent/15 border-accent/50 text-accent' : 'bg-card2 border-line/10 text-soft hover:border-accent/40'}`}
      >
        {opciones.map(([id, texto]) => <option key={id} value={id}>{texto}</option>)}
      </select>
      <span className="pointer-events-none absolute right-2.5 text-[9px] opacity-60">▼</span>
      {!activo && (
        <span className="pointer-events-none absolute left-3 text-xs font-semibold text-soft bg-card2 pr-1">
          {titulo}
        </span>
      )}
    </label>
  );
}

function Ficha({ valor, texto, alerta, chico }) {
  return (
    <div className={`bg-card border rounded-2xl px-4 py-3 ${alerta && valor > 0 ? 'border-red-500/50' : 'border-line/8'}`}>
      <p className={`font-black leading-none ${chico ? 'text-[17px] pt-1' : 'text-2xl'} ${alerta && valor > 0 ? 'text-red-400' : 'text-fg'}`}>{valor}</p>
      <p className="text-[10.5px] text-muted mt-1.5 uppercase tracking-wide">{texto}</p>
    </div>
  );
}

function Fila({ c, abierta, elegida, onAbrir, onElegir, onGuardar, anotaciones, onAnotar, vencida }) {
  const sinResponder = c.tipo === 'privado' && c.situacion !== 'cerrada';
  const etiquetas = c.etiquetas || [];
  const ultima = anotaciones[anotaciones.length - 1];
  const quien =
    c.tipo === 'anonimo'
      ? 'Anónima · no se guardó ningún dato'
      : [c.nombre || 'Sin nombre', c.email, c.telefono, c.zona].filter(Boolean).join(' · ');

  return (
    <div
      onClick={onAbrir}
      className={`bg-card border rounded-2xl px-4 py-3 cursor-pointer transition ${
        elegida ? 'border-accent bg-accent/5' : 'border-line/8 hover:border-accent/40'
      } ${sinResponder ? 'border-l-[3px] border-l-red-400' : ''} ${c.borrada ? 'opacity-60' : ''}`}
    >
      {/* 🔴 LA ESTRELLA, SOLA Y ARRIBA A LA DERECHA (Vic, 11-10-2026). Antes era de 14 px,
          gris, pegada al casillero de selección y con el nombre sólo en el globito al pasar el
          mouse: había un filtro de prioritarias y ninguna forma visible de marcar una. Acá no
          compite con nada, es de 20 px y cuando está apagada igual se ve el contorno. */}
      <button
        onClick={(e) => { e.stopPropagation(); onGuardar({ prioritaria: !c.prioritaria }); }}
        title={c.prioritaria ? 'Quitar de prioritarias' : 'Marcar como prioritaria'}
        aria-pressed={!!c.prioritaria}
        className={`float-right ml-2 -mt-0.5 p-1 rounded-lg transition ${
          c.prioritaria ? 'text-accent' : 'text-faint/60 hover:text-accent hover:bg-accent/10'
        }`}
      >
        <Star size={20} strokeWidth={2.2} fill={c.prioritaria ? 'currentColor' : 'none'} />
      </button>

      <div className="flex flex-wrap gap-2 items-center text-[11.5px] text-muted">
        <input
          type="checkbox"
          checked={elegida}
          onClick={(e) => { e.stopPropagation(); onElegir(); }}
          onChange={() => {}}
          className="w-4 h-4 accent-amber-500 shrink-0 cursor-pointer"
        />
        <span className="font-mono text-accent font-bold">{num(c.id)}</span>
        <span>{fechaHora(c.creado_en)} h</span>
        <span className={`px-2 py-0.5 rounded-full text-[10.5px] font-bold ${COLOR_TIPO[c.tipo]}`}>{ROTULO[c.tipo]}</span>
        <span className="px-2 py-0.5 rounded text-[10.5px] font-bold bg-line/7 text-soft">
          {c.situacion === 'nueva' ? 'Nueva' : c.situacion === 'en_curso' ? 'En curso' : 'Cerrada'}
        </span>
        {c.atendida_por && (
          <span className="px-2 py-0.5 rounded text-[10.5px] font-bold bg-accent/14 text-accent">
            {PERSONAS.find((x) => x.id === c.atendida_por)?.texto}
          </span>
        )}
        {etiquetas.map((e) => (
          <span key={e} className="px-2 py-0.5 rounded text-[10.5px] font-semibold bg-line/8 text-soft">{e}</span>
        ))}
        {c.proximo_paso && c.situacion !== 'cerrada' && (
          <span className={`px-2 py-0.5 rounded text-[10.5px] font-semibold ${vencida ? 'bg-red-400/15 text-red-400' : 'bg-accent/14 text-accent'}`}>
            {vencida && <AlarmClock size={10} className="inline mr-1 -mt-0.5" />}
            → {PASOS.find((p) => p.id === c.proximo_paso)?.texto}
            {c.recordar_el && ` · ${c.recordar_el}`}
          </span>
        )}
      </div>

      <p className="text-[14px] font-semibold text-fg mt-2 leading-snug">{c.tema}</p>
      <p className="text-[12px] text-muted mt-1">{quien}</p>
      {ultima && !abierta && (
        <p className="text-[12px] text-muted italic mt-1 truncate">✎ {ultima.texto}</p>
      )}

      {abierta && <Detalle c={c} onGuardar={onGuardar} etiquetas={etiquetas} anotaciones={anotaciones} onAnotar={onAnotar} />}
    </div>
  );
}

function Bitacora({ anotaciones, onAnotar }) {
  const [texto, setTexto] = useState('');
  const [anotando, setAnotando] = useState(false);

  async function enviar() {
    const limpio = texto.trim();
    if (!limpio) return;
    setAnotando(true);
    await onAnotar(limpio);
    setTexto('');
    setAnotando(false);
  }

  return (
    <div className="space-y-2">
      <p className="text-[11px] text-muted font-semibold">ANOTACIONES</p>

      {anotaciones.length > 0 && (
        <ul className="space-y-2 border-l-2 border-line/10 pl-3">
          {anotaciones.map((n) => (
            <li key={n.id}>
              <p className="text-[10.5px] text-faint font-mono">
                {fechaHora(n.creado_en)} · {n.autor === 'migrado' ? 'anotación anterior' : n.autor?.split('@')[0]}
              </p>
              <p className="text-[12.5px] text-soft leading-relaxed whitespace-pre-wrap">{n.texto}</p>
            </li>
          ))}
        </ul>
      )}

      <div className="flex gap-2 items-start">
        <textarea
          rows={2}
          value={texto}
          onChange={(e) => setTexto(e.target.value)}
          onKeyDown={(e) => {
            // Enter manda; Mayúsculas+Enter hace un renglón nuevo.
            if (e.key === 'Enter' && !e.shiftKey) {
              e.preventDefault();
              enviar();
            }
          }}
          placeholder="Escribí qué pasó: le contesté, me llamó, quedamos en…"
          className="flex-1 bg-input text-fg border border-line/10 rounded-lg px-2.5 py-2 text-xs resize-y placeholder:text-faint focus:outline-none focus:border-accent"
        />
        <button
          onClick={enviar}
          disabled={anotando || !texto.trim()}
          className="bg-accent text-[#10131a] rounded-lg px-3.5 py-2 text-xs font-bold shrink-0 disabled:opacity-40 inline-flex items-center gap-1.5"
        >
          {anotando ? <Loader2 size={13} className="animate-spin" /> : <Send size={13} />} Anotar
        </button>
      </div>
    </div>
  );
}

function Detalle({ c, onGuardar, etiquetas, anotaciones, onAnotar }) {
  /* Aviso de «elegí el próximo paso primero». Se apaga solo en cuanto se elige uno.
     ⚠️ Va acá y no en Fila: los controles de Situación y Próximo paso viven en ESTE
     componente. Puesto en Fila compilaba igual y reventaba recién al abrir una consulta,
     con «faltaPaso is not defined». */
  const [faltaPaso, setFaltaPaso] = useState(false);
  const cerrada = c.situacion === 'cerrada';

  function alternarEtiqueta(e) {
    const nuevas = etiquetas.includes(e) ? etiquetas.filter((x) => x !== e) : [...etiquetas, e];
    onGuardar({ etiquetas: nuevas });
  }

  function cambiarSituacion(situacion) {
    // Al cerrar hace falta decir cómo terminó; al reabrir se limpia el desenlace.
    if (situacion === 'cerrada') return onGuardar({ situacion, desenlace: 'respondida', proximo_paso: null, recordar_el: null });

    /* 🔴 Pasar a «En curso» exige decir qué sigue (11-10-2026). Es el único campo que se
       obliga además del cierre, y por el mismo motivo: dejarlo vacío no es un olvido, es una
       contradicción —estás diciendo «la estoy trabajando» y no decís qué—. Sin esto, la
       consulta desaparece de «Sin accionar» y no aparece en ningún próximo paso: queda en una
       tierra de nadie donde nadie la vuelve a mirar.

       No se obliga nada más. Un campo obligatorio no produce datos, produce la primera opción
       de la lista: el filtro deja de estar vacío y pasa a estar MAL, que es peor porque uno le
       cree. Lo que falta se ve en los menús: «Sin tomar (N)» y «Sin próximo paso (N)». */
    if (situacion === 'en_curso' && !c.proximo_paso) {
      setFaltaPaso(true);
      return;
    }
    setFaltaPaso(false);
    onGuardar({ situacion, desenlace: null, episodio: null, duplicada_de: null });
  }

  return (
    <div className="mt-3 pt-3 border-t border-dashed border-line/15 space-y-3" onClick={(e) => e.stopPropagation()}>
      {c.detalle && <p className="text-[13px] text-soft leading-relaxed whitespace-pre-wrap">{c.detalle}</p>}

      <p className="text-[12px] text-muted">
        <b className="text-fg">Permiso para contarlo:</b>{' '}
        {/* En una anónima decir «sin nombre» confunde: no hay nombre guardado en ninguna parte. */}
        {c.tipo === 'privado'
          ? 'no corresponde (es privada)'
          : !c.permiso_uso
            ? 'no'
            : c.tipo === 'anonimo'
              ? 'sí (es anónima: no hay nombre que ocultar)'
              : 'sí, sin nombre'}
      </p>

      <div className="flex flex-wrap gap-1.5 items-center">
        <span className="text-[11px] text-muted font-semibold mr-1">Temas</span>
        {ETIQUETAS.map((e) => (
          <button key={e} onClick={() => alternarEtiqueta(e)} className={chip(etiquetas.includes(e))}>{e}</button>
        ))}
      </div>

      <div className="flex flex-wrap gap-2 items-center">
        {/* Quién se ocupa. Primero de la fila a propósito: es lo que se decide apenas llega
            la consulta, antes de ponerle estado o próximo paso. */}
        <span className="text-[11px] text-muted font-semibold">Quién</span>
        <select
          value={c.atendida_por || ''}
          onChange={(e) => onGuardar({ atendida_por: e.target.value || null })}
          className={`${controlito} ${c.atendida_por ? 'text-accent font-semibold' : ''}`}
        >
          <option value="">Sin tomar</option>
          {PERSONAS.map((x) => <option key={x.id} value={x.id}>{x.texto}</option>)}
        </select>

        <span className="text-[11px] text-muted font-semibold">Situación</span>
        <select value={c.situacion} onChange={(e) => cambiarSituacion(e.target.value)} className={controlito}>
          <option value="nueva">Nueva</option>
          <option value="en_curso">En curso</option>
          <option value="cerrada">Cerrada</option>
        </select>

        {!cerrada && (
          <>
            <span className={`text-[11px] font-semibold ${faltaPaso ? 'text-red-400' : 'text-muted'}`}>Próximo paso</span>
            <select
              value={c.proximo_paso || ''}
              onChange={(e) => { const v = e.target.value || null; if (v) setFaltaPaso(false); onGuardar({ proximo_paso: v }); }}
              className={`${controlito} ${faltaPaso ? 'border-red-400 text-red-400' : ''}`}
            >
              <option value="">Sin definir</option>
              {PASOS.map((p) => <option key={p.id} value={p.id}>{p.texto}</option>)}
            </select>
            <span className="text-[11px] text-muted font-semibold">Recordar el</span>
            <input type="date" value={c.recordar_el || ''} onChange={(e) => onGuardar({ recordar_el: e.target.value || null })} className={controlito} />

          </>
        )}

        {faltaPaso && (
          <span className="text-[11.5px] text-red-400 font-semibold basis-full">
            Para ponerla en curso, elegí primero qué sigue.
          </span>
        )}

        {cerrada && (
          <>
            <span className="text-[11px] text-muted font-semibold">Cómo terminó</span>
            <select value={c.desenlace || 'respondida'} onChange={(e) => onGuardar({ desenlace: e.target.value })} className={controlito}>
              {DESENLACES.map((d) => <option key={d.id} value={d.id}>{d.texto}</option>)}
            </select>
            {c.desenlace === 'episodio' && (
              <input type="number" min="1" placeholder="Nº" value={c.episodio || ''} onChange={(e) => onGuardar({ episodio: Number(e.target.value) || null })} className={`${controlito} w-20`} />
            )}
            {c.desenlace === 'duplicada' && (
              <input type="number" min="1" placeholder="Nº de la original" value={c.duplicada_de || ''} onChange={(e) => onGuardar({ duplicada_de: Number(e.target.value) || null })} className={`${controlito} w-36`} />
            )}
          </>
        )}
      </div>

      <Bitacora anotaciones={anotaciones} onAnotar={onAnotar} />

      {(c.email || c.telefono) && (
        <div className="flex flex-wrap gap-2">
          {c.telefono && enlaceWhatsApp(c.telefono) && (
            <a
              /* El enlace lo arma `lib/telefono.js`, que le pone el país si falta y el 9 que
                 WhatsApp exige para los celulares argentinos. Antes se armaba acá sacándole
                 todo lo que no fuera número, y con "11 5555 5555" salía un número inexistente:
                 WhatsApp decía «no está en WhatsApp» y parecía problema del contacto. */
              href={enlaceWhatsApp(c.telefono)}
              target="_blank"
              rel="noreferrer"
              title={`Abrir WhatsApp con ${c.telefono}`}
              className="inline-flex items-center gap-1.5 bg-card2 border border-line/10 rounded-lg px-3 py-1.5 text-xs font-semibold hover:border-accent/40"
            >
              <Phone size={13} /> WhatsApp a {c.telefono}
            </a>
          )}
          {c.email && (
            <a
              // La dirección se corta en el primer "?" y se codifica: aunque una
              // dirección rara llegue a guardarse, no puede meter una copia oculta
              // ni un texto propio en el mensaje que escribimos.
              href={redactarEnGmail(c.email, 'Detrás del Cartel — tu consulta ' + num(c.id))}
              target="_blank"
              rel="noreferrer"
              title={`Escribir a ${c.email} desde ${CUENTA_DEL_PODCAST}`}
              className="inline-flex items-center gap-1.5 bg-card2 border border-line/10 rounded-lg px-3 py-1.5 text-xs font-semibold hover:border-accent/40"
            >
              <Mail size={13} /> Responder a {c.email}
            </a>
          )}
          {/* Lo que Vic no tenía cómo saber y por eso desconfiaba del botón: desde qué
              dirección sale la respuesta. */}
          {c.email && (
            <p className="basis-full text-[11px] text-faint mt-0.5">
              El mail sale desde <b className="text-muted">{CUENTA_DEL_PODCAST}</b>
            </p>
          )}
        </div>
      )}
    </div>
  );
}
