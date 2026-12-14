## 🆕 14-12-2026 (17:00) — Panel de Métricas: YouTube automático, retención, medición propia de la web y consultas por origen
**Qué funciona ya:**
- **Captura automática** (antes solo con el botón «Actualizar»): `tools/capturar-metricas.mjs` (Zernio IG/TikTok + YouTube), la corre launchd `~/Library/LaunchAgents/com.detrasdelcartel.metricas.plist` a las **08:20 y 20:20**, sin depender del servidor. Log: `datos-reels/captura.log`. Probado: exit 0. Nota: YouTube **sí** se capturaba; va a `datos-reels/metricas_podcast.jsonl` (no a `metricas.jsonl`). Hoy: canal 10 suscriptores; episodio #1 96 vistas, 7 me gusta, 4 comentarios.
- **Origen de cada consulta:** la columna `consultas.origen` YA existía (sql/01; la base la exige vacía en las anónimas). Ahora el formulario la manda (`src/medicion.js → origenTexto()`: utm_source/medium/campaign o el sitio que la mandó, primer origen de la visita). Panel: «Consultas recibidas por origen» (solo cuenta, sin datos personales). Sin migración.
- **Spotify y Apple:** «sin datos: no hay API (carga manual abajo)», nunca cero.
- **Eventos de la web** (`src/medicion.js` + `POST /api/evento` + `lib/eventos.js`): visita (1 por sesión), clic_consulta (enlace a #buzon o empezar a escribir en el formulario), consulta_enviada; con origen; sin cookies ni IP. En localhost ya se guardan en `datos-reels/eventos_web.jsonl` y se ven en el panel («La web: visitas y consultas»).
**Pendiente (necesita a Vic):**
1. **Retención de YouTube:** el código está (`traerYouTube` → YouTube Analytics, % y tiempo promedio visto por episodio) pero el permiso actual no incluye `yt-analytics.readonly`. Ya se agregó a `tools/youtube-auth.py`: Vic corre `python3 tools/youtube-auth.py`, acepta en Google, y desde la próxima captura aparece. Si Google contesta 403, además hay que habilitar «YouTube Analytics API» en el proyecto de Google Cloud. El panel lo muestra como «pendiente: …».
2. **Visitas reales de la web:** (a) correr `sql/07_eventos_web.sql` en el SQL Editor del Supabase del podcast (la cuenta está separada a propósito; no se maneja desde esta Mac) y (b) publicar la web con estos cambios (no se publicó: falta OK de Vic). Hasta entonces, en Vercel los eventos se descartan en silencio (la web no se rompe) y el panel muestra el aviso.
3. **Para atribuir por red:** los enlaces de historias/bio deben llevar `?utm_source=instagram&utm_medium=historia` (o bio, tiktok, youtube).
**Copias:** `*.bak_metricas_20261214` de lib/reels.js, lib/consultas.js, src/dev/reels/Metricas.jsx, src/Formulario.jsx, src/App.jsx, app/api/reels-local/[accion]/route.js, tools/youtube-auth.py; checkpoint git `1e2a995`. Probado: portada 200, /api/evento 200 (y rechaza tipos inválidos), panel Reels → Métricas carga en el navegador. Aviso previo (no de este cambio): React marca claves repetidas en la consola del panel (filas de métricas duplicadas por capturas del mismo minuto).

## 🆕 14-12-2026 — Primer reel/historia del jingle «Modern Pop» (CN242 Reel · CN243 Historia), en Estrategia → Producción «Para aprobar» (lo aprueba Daniel)
- **Logo:** el EXACTO de la portada de la web: `src/assets/logos/12-emblema-cobrizo-final-TRANSPARENTE-764.webp` (el que importa `App.jsx` para el hero). Verificado contra una captura de localhost:5173 sobre el fondo de la web rgb(6,9,14): diferencia media 4/255 (solo reescalado). Copia para Vic en iCloud «Temporal Claude/logo-negro-para-confirmar.png».
- **Música:** `~/Downloads/Detras del cartel cortina original con derechos/Detras del cartel modern pop/Detrás del Cartel modern pop.wav` (29 s; 108 BPM; último acorde 27,75 s). Beats, golpes (HPSS) y sílabas con librosa (stem «0 Lead Vocal.wav»); palabras con Whisper → subtítulos palabra por palabra en la sílaba cantada.
- **Piezas:** micrófono y cartel aislados sobre negro con Nano Banana 3 (0 puntos); micrófono cantando con Flow Omni 1.2 Flash (**30 puntos**, quedan 930). El resto por capas en la Mac (fragmentos Voronoi del logo exacto, piano «REAL ESTATE PODCAST» con 17 pisadas en golpes de batería y «PODCAST» que brilla y se queda, cartel que baila un vaivén por beat, espiral una pieza por beat, encastre en el último acorde con destello en el borde y chispas).
- **Versiones (28,9 s, 1080×1920, −13,6 LUFS):** Reel (cierre «Podcast · Spotify · YouTube · Apple» + detrasdelcartel.com + «Link en la bio») e Historia (igual sin «Link en la bio»; nada clave arriba de y=420 para el sticker de enlace). Lo clave de ambas está entre y=420 y 1500. Primer cuadro = último (loop).
- **Archivos:** Estudio `cuentas/cuenta2/proyectos/2026-12-14 jingle modern pop/` (versiones/v1 + fuentes: montar_ddc.py, ritmo.json, palabras.json, piezas y clip de Flow). Copias en `cuentas/inmovalue/proyectos/2026-12-14 CN242…/CN243…` porque Estrategia solo acepta videos de esa ruta o la Pizarra. Borradores a la papelera de la Mac.

## 📧 12-12-2026 — Mail de lanzamiento del episodio 1 (desde InmoValue) y su métrica
- El mail se arma en la app de comunicaciones (borrador `87fb1093-9670-4782-abbb-794322cf3d0f`, sin enviar). El botón y la imagen llevan a `https://www.inmovalue.com/j/87fb1093-9670-4782-abbb-794322cf3d0f/ir/podcast-ep1`, que redirige a `detrasdelcartel.com/#episodio` con UTM (`inmovalue_email / email / 87fb1093-9670-4782-abbb-794322cf3d0f`). Un clic por persona queda en InmoValue; el sitio del podcast **sigue sin analítica propia**.
- **Métrica (Vic 12-12):** 35–50 clics = el mail funciona; 200 = meta soñada. Se compara con La Justa por clics y por informes de valor (IDV) de la campaña. Dato en comunicaciones: `com_eventos_mc` con `detalle.destino='podcast-ep1'`; IDV con `origen_campania=87fb1093-9670-4782-abbb-794322cf3d0f`.
- El panel de Métricas de este módulo (IG/TikTok/YouTube/Spotify/Apple) no tiene lugar para el mail; para no escribir código, la métrica vive acá y en Estrategia → Registro. Sumar una tarjeta al panel necesitaría código nuevo (no hecho).

- **Rediseño 12-12 (Stitch, solo borrador):** diseño de referencia de Stitch (`inmovalue-caja-herramientas/sandbox/outputs/stitch/mail_ddc_rediseno_0.png`) portado al borrador `87fb1093-9670-4782-abbb-794322cf3d0f`: una columna 600 px, tarjetas con esquinas de 26–28 px, un único botón «Mirá el episodio →» (naranja `#E07B1F`, ancho completo, 18 px) justo bajo la imagen, sin pastilla «Episodio 1 · 22 min» y sin «22 minutos» (cuerpo y preheader), texto 16 px, imagen nueva `podcast/episodio-1-miniatura-play-redonda-2522e7cf.jpg` (esquinas redondeadas y ▶ dibujados en la imagen, para Outlook). Vistas lado a lado en iCloud «Temporal Claude» (`mail-podcast_rediseno_*`). Vista previa hecha con Chrome (no es un cliente de correo real: Outlook/Gmail sin probar). Sin enviar ni encolar.

- **Ajuste 12-12 (logo):** Vic vio la insignia redonda de Detrás del Cartel (arriba a la derecha de la miniatura) muy chica y con mucho blanco. Se recortó el blanco del logo y se agrandó (de ~100 a 200 px sobre 1000, insignia redondeada). Imagen en uso: `podcast/episodio-1-miniatura-logo-redondeado-f0dcc365.jpg`; las intermedias `…-logo-grande-a6369801` y `…-logo-completo-7f8c43c7` y `…-play-redonda-2522e7cf` quedaron sin uso en R2. El logo horizontal de InmoValue del encabezado ya estaba casi sin margen (9 px de 560): no se tocó.

- **Ajuste 12-12 (posición del logo):** la insignia tapaba parte de la cabeza de Daniel. Ahora mide 150 px (entre los ~100 de antes y los 200) y está pegada a la esquina superior derecha, sin tocar caras ni el texto «no se vende». Imagen en uso: `podcast/episodio-1-miniatura-logo-esquina-c6fbe9d1.jpg`. Pendiente de ojo de Vic: el ▶ central sigue tapando parte de la cara del hombre de la izquierda.

- **Mock-up de encabezados 12-12 (solo vista previa, borrador SIN tocar):** página con 4 encabezados 100 % InmoValue (logo horizontal real de `inmovalue-webpage-app/public/logo-header.png` recortado sin la frase «Contenido inmobiliario de valor», 971 px de ancho; tagline «Vendé con datos, no con promesas»), cada uno en 375 y 600 px con el resto del mail debajo, y dos versiones del ▶ (A actual / B más chico y semitransparente). Esquemas pedidos a Stitch (`sandbox/outputs/stitch/mail_ddc_encabezados_0.png`; su logo es redibujado, no el real). Archivos en iCloud «Temporal Claude»: `mail-podcast_mockup-encabezados.html`, `mail-podcast_encabezados-Stitch.png`. A la espera de que Vic elija número y A/B; recién ahí se aplica al borrador y se sube la imagen nueva a R2.

- **Corrección 12-12 (mock-up de encabezados):** Vic pidió que los encabezados los haga Stitch, no armados a mano. La página hecha a mano quedó descartada (se retiró de Temporal Claude). La página vigente es `mail-podcast_encabezados-Stitch.html` en iCloud «Temporal Claude»: muestra solo imágenes de Stitch sin retocar (`sandbox/outputs/stitch/mail_ddc_encabezados_0.png` con los 4 numerados y pantallas completas `mail_ddc_enc_1_1`, `_3_2`, `_4_1`; la del 2 no se generó). Límites: Stitch no acepta imagen de referencia, así que el logo es redibujado, no el real; algunas pantallas inventan la foto del episodio. Borrador sin tocar.

- **Aplicado 12-12 (elección de Vic: encabezado 3 + ▶ B):** bloque 0 = tarjeta blanca redondeada (28 px) con el logo horizontal real a la izquierda (`inmovalue/logo-horizontal-inmovalue-limpio-39ca7ed2.png`, 800 px, se muestra a 300 px), línea ámbar y frase «Vendé con datos, no con promesas» a la derecha; ancho fluido, responsive. Miniatura con ▶ más chico y semitransparente (`podcast/episodio-1-miniatura-play-chico-17fdf6ba.jpg`; insignia 150 px en la esquina). Imágenes nuevas, nada pisado. Vista: localhost:4400 (campaña `87fb1093…`). Borrador, sin enviar ni encolar; La Justa sin tocar.

- **12-12-2026 · Buzón:** las 2 consultas del 11-10 (pruebas) se marcaron `borrada=true`, sin DELETE (reversible desde la papelera de `/consultas`); tabla `consultas` con 2 filas, ninguna activa. Detalle en `MODULO_CONSULTAS.md`.

## 📲 11-12-2026 — PUBLICADOR DE REELS (Instagram + TikTok vía Zernio): LOS 14 REELS ESTÁN PROGRAMADOS

**Si retomás acá: leé `MODULO_REELS.md` §0 (estado al cierre) y §9 (pendientes).** Es corto y está al día.

- **Qué es:** solapa local (botón ✈ de la barra flotante, `localhost:5173`): Carga · Asignación · Programación (semana y mes, arrastrar y soltar, doble clic para editar) · Previsualización (celular IG/TikTok con sonido, barra y recorrido) · Métricas (gráficos; IG/TikTok por Zernio, YouTube por API, Spotify/Apple a mano) · Configuración. Recuerda dónde estabas si se recarga. **No es una app de contenido; no toca nada de InmoValue.**
- **Estado:** **14 reels (R02→R15) programados en Zernio**, un reel por día a las **20:30 de Buenos Aires**, 12→23-12 y 26-27-12 (sin 24, 25, 31). R01 se publicó a mano. Verificado contra Zernio (14 de 14 coinciden; cuentas activas). `publicacion_real` ENCENDIDA (OK de Vic). Videos en el SSD (`/Volumes/VM 2TB/Detras del cartel/Reels/R01…R15`).
- **Cuentas:** Zernio propia (Gmail del podcast). Instagram vía **Facebook** (página «Detras del cartel», portfolio propio) — necesario para colaboradores; TikTok «for Business» (**solo público**). Colaboran en Instagram **inmovalue** y **brynre** (ese orden); TikTok no tiene colaboración. No se publica en Facebook.
- 🔴 **Lo primero a mirar: R02, sáb 12-12 20:30** (invitaciones a inmovalue y brynre y su orden; carátula de IG y de TikTok; que TikTok publicó). Hay un día de margen antes de R03. **Avisar antes a Daniel** (la invitación puede no notificarle).
- 🔴 **No verificado:** que cada red publique y aplique la carátula (nunca salió nada desde la herramienta); el orden de los colaboradores; las pantallas en un navegador (se probó por API y sintaxis, y Vic las usó).
- 🔴 **Zernio: 60 pedidos/min (429) y listas de a 10:** ya resuelto en código (reintento + paginación con control de total); ver `MODULO_REELS.md` §8.
- **R14 sale tal cual** (subtítulo «14 por 100»; audio 4 %): decisión de Vic. El método de validación se copió del de InmoValue (§6c).

## 🚀 10-12-2026 (CIERRE DEL DÍA) — CAP 01 PUBLICADO EN LAS TRES PLATAFORMAS

**Si retomás acá y no sabés nada: leé `MODULO_EPISODIOS.md` §7.** Es el procedimiento entero,
paso por paso, escrito después de hacerlo de verdad. Lo de abajo son sólo las conclusiones.

### Dónde está publicado — las tres encendidas
| | |
|---|---|
| YouTube | https://youtu.be/6RlbgN5UPXs · público, HD, miniatura propia, 8 capítulos, subtítulos arriba |
| | La lista «Detrás del Cartel» quedó **marcada como podcast** (`podcastStatus: enabled`) |
| Spotify | https://open.spotify.com/show/1ksoLOg5L9V1VlKSNnZz2b · con VIDEO, portada cuadrada, miniatura 16:9 e índice con minutos |
| Apple | https://podcasts.apple.com/podcast/id6845735157 · alta por RSS aprobada el **mismo día** |
| La web | detrasdelcartel.com · **los tres botones encendidos**, ningún «PRÓXIMAMENTE» |

🔴 **Normal y no hay nada que hacer:** el buscador de Apple todavía no lo encuentra y la ficha
dice «Episodios: 0». Apple relee el RSS cada varias horas e indexa en días. Verificado el mismo
día que el RSS de Spotify entrega **audio/mpeg de 21,7 MB**: subiendo el MP4 a Spotify, el audio
para Apple y el resto lo genera Spotify solo. No hay que subir nada aparte.

### Cadencia (Vic, 10-12, manda sobre lo que decía el RUNBOOK)
**Uno cada 15 días**, no los tres juntos. El CAP 01 salió el 10-12 → el CAP 02 va cerca del
25-12. ⚠️ Apple demora los programas nuevos del 24-12 al 1-1, pero eso es sólo para altas: un
episodio de un programa ya aprobado entra igual.

### 🔴 Las ocho cosas que aprendimos a los golpes (todas ya en código)
1. **Manda el audio, no la escaleta.** La escaleta decía 96 %, el video dice 95 %; decía 15 %,
   dicen 10 %. Todo número y nombre se cruza contra la transcripción antes de publicar.
2. **Nada a medio escribir sale**: hay un freno que corta la subida si encuentra «[BORRADOR»
   o paréntesis sin completar. Subió una vez así y lo vio Vic, no un control.
3. **Las miniaturas propias piden el canal verificado por teléfono.** Sin eso, 403.
4. **Un paso secundario que falla no puede tirar abajo 2,4 GB**: el id del video se guarda
   apenas termina la subida. Si no, el próximo clic sube un duplicado.
5. **El 1080p de YouTube tarda.** Se borró un video de 2,4 GB creyendo que había subido mal.
   `tools/estado-episodio.py` lo dice en vez de adivinar.
6. **En Spotify va el VIDEO, no el audio**: lo entrega como video ahí y como audio por RSS al
   resto. Y usa DOS imágenes, cuadrada y 16:9.
7. **Los minutos SÍ van en la descripción de Spotify.** Lo avisa su propia pantalla.
8. **Los subtítulos van ARRIBA del cuadro** (WebVTT `line:0%`): abajo tapan los rótulos con
   los nombres. No está documentado por YouTube; se probó y funciona.

### Lo que NO sale por API, y por qué
- **Marcar la lista de YouTube como podcast.** `playlists.update` con `status.podcastStatus`
  devuelve `failedPrecondition` sin decir cuál falta. 🔴 **Resuelto: la lista necesita una
  imagen CUADRADA.** Está en la referencia de errores de la API, no en la guía. La imagen de
  lista que YouTube hereda del primer video es 16:9 y por eso nunca alcanzaba. Se carga una
  portada cuadrada desde Studio y recién ahí acepta. Hecho y verificado: `podcastStatus: enabled`.
  🔴 Antes de resolverlo afirmé dos veces una causa equivocada; lo destrabó Vic mandándome a
  buscar en los foros. **Si un error de API no dice la causa, se busca la referencia de errores,
  no se adivina.**
- **Publicar en Spotify.** No existe API pública. Por eso la app deja todo listo para pegar.

### Cuentas e infraestructura
- **Google Cloud propio del podcast** (`detras-del-cartel`), app OAuth «Detras del Cartel» **en
  producción** — en «Prueba» el permiso vence a los 7 días. Detalle y trampas en
  `PLATAFORMAS.md`. 🔴 No borrar el dominio de Supabase de los dominios autorizados: ahí vuelve
  el login de `/consultas`.
- Credenciales en el home con permisos 600: `~/.detrasdelcartel-oauth-client.json` y
  `~/.youtube-podcast-token.json`. Nunca en el repo, nunca impresas.

### 🍏 Apple: lo que hay que saber (hecho el 10-12, no se repite nunca más)
- **El alta es por RSS y una sola vez**: el feed lo genera Spotify
  (Configuración → Disponibilidad → Distribución RSS) y se pega en Podcasts Connect.
- **No lleva banner.** Es la única de las tres. El degradado oscuro del fondo lo **calcula
  Apple** con los colores de la portada cuadrada; no hay campo ni archivo que subir. Lo único
  que se controla es la portada.
- **Una sola categoría.** El panel deja marcar una (quedó **Business**), aunque la
  documentación hable de tres. Vic: *«es importante para con quién me va a comparar o a quién
  se lo va a recomendar»*.
- **«Este programa no incluye contenido de terceros»** va marcado: el jingle y la música son
  propios o de biblioteca, no hay material de otro.
- **El enlace de la web va SIN país**: `podcasts.apple.com/podcast/id6845735157`. Con `/ar/`
  fijo, el que entra desde afuera cae en una tienda que no es la suya.
- Cuenta del alta: el Apple ID del podcast (el mail del programa), **no** el personal de Vic.

### 📺 El reproductor de la web se agrandó (10-12)
Vic lo veía con poca definición. YouTube sirve la resolución según el tamaño de la caja: a
764 px entregaba 720p. Con `lg:-mx-16 xl:-mx-24` la tarjeta pasó a **974 px** en escritorio y
ahí entrega 1080p. **En el celular no cambió nada** (sigue en ~322 px): las clases son sólo de
escritorio. Se hizo con el sitio sin tráfico, a pedido de Vic.

### 🔴 La lección más cara del día: investigar una plataforma NO alcanza
Cuatro cosas que la investigación daba por ciertas y el panel real desmintió: los minutos SÍ
van en Spotify, van DOS imágenes y no una, se sube el VIDEO y no el audio, y las categorías son
una y no tres. Vic: *«esto con la investigación así no me lo decís»*. `INVESTIGACION_PLATAFORMAS.md`
arranca ahora con ese aviso: **lo investigado es un borrador hasta que se ve el panel**.

### Pendiente — lo que queda abierto al cerrar el chat
1. **Miniatura del CAP 02**: elegir entre `2 AÑOS / y nadie habla` y `NADIE / quiere decirlo
   primero` (las dos armadas y probadas en `Miniaturas/_trabajo/CAP02/`). **Decide Vic.**
2. **Aprobar los títulos** del 2 y el 3:
   · `Nadie quiere decirlo primero: la casa heredada | Detrás del Cartel #2`
   · `El 70% vende para comprar: la operación simultánea | Detrás del Cartel #3`
3. **Los textos del 2 y el 3** (resumen y respuestas) en sus `ajustes.json`.
4. **CAP 03, minuto 4:32**: la transcripción dice «Parecía Cambosa» y nadie sabe qué palabra es.
   Hasta saberlo no se corrige (se agrega a `CORRECCIONES` en `transcribir-episodio.py`).
5. 🎵 **Música: del CAP 04 en adelante va un jingle con licencia.** El bumper actual
   (`DetrasDelCartel_2126_Track3.mp3`, 12 s en el video) se generó con **Suno en cuenta
   gratuita**: Vic capturó la reproducción porque no lo dejaba descargar, y el MP3 es una
   conversión con ffmpeg sin metadatos de Suno. En el plan gratuito no hay uso comercial, y
   según la ayuda oficial de Suno **suscribirse después no da derechos hacia atrás**.
   **Decisión de Vic (10-12): los CAP 01, 02 y 03 quedan como están** —ya editados, el 01 ya
   publicado— **y se cambia del CAP 04**. Riesgo asumido, planteado y discutido.
   Para el 04 (cerca del 24-01): un mes de Suno Pro y regenerar bajando el archivo de verdad,
   o música de biblioteca comercial (Mixkit, la que ya se usa en los Shorts). **Guardar el
   comprobante y la fecha** del tema que se publique.
6. Opcional, para cuando haga falta: páginas por episodio (`/ep/N`) — habilitan los botones de
   compartir y el SEO por capítulo; LinkedIn como cuarta plataforma en `plataformas.py`.

---

## 👁️ 10-12-2026 (tarde, después de que Vic probara el panel) — LAS MINIATURAS SE VEN EN LA APP

Vic apretó «Miniatura», se generaron **dos archivos** y la pantalla no mostraba ninguno:
*«no entiendo esto, ¿tiene preview?»*. Tenía razón: el panel corría las herramientas pero no
enseñaba el resultado. Arreglado (commit `7430ceb`):

- **Las tres imágenes del capítulo se ven en su tarjeta y en grande con un clic**: la miniatura
  que se sube, la hoja de control (la misma al tamaño chico real) y la prueba en los 8 lugares.
- **Botones numerados 1 · Fondo → 2 · Miniatura → 3 · Probar**, y el pie dice qué deja cada paso.
- **El semáforo «Probada» ahora se apaga** si la miniatura se rehízo después de la prueba.
  Es lo que le estaba pasando al CAP 01 y la pantalla seguía diciendo que estaba probada.

🔴 **Dato para el que toque la CSP:** `lib/csp.js` permite `blob:` en `img-src` **sólo
trabajando**, porque la vista previa se muestra desde la memoria del navegador (el permiso
viaja en una cabecera y `<img>` no manda cabeceras). **En producción la cabecera quedó
idéntica**, y hay una prueba que lo comprueba. La CSP ya no está escrita dentro de `proxy.js`:
se mudó a `lib/csp.js` para poder probarla sin levantar el servidor. `npm run probar` → 37 OK.

---

## 🎬 10-12-2026 (tarde) — PANTALLA DE EPISODIOS, MINIATURAS POR CÓDIGO Y LA ZONA SEGURA DEL REPRODUCTOR

Trabajo hecho de forma autónoma, con Vic fuera. Detalle completo en `MODULO_EPISODIOS.md` §9 y §10.

### 🔴 Lo más importante que se descubrió: el centro de la miniatura va VACÍO
Se midió sobre el **reproductor embebido real** (WebKit, iPhone 15 Pro, sirviéndole nuestra
miniatura como póster con Playwright): **el botón de play cae siempre en el centro exacto
(x 40-60 % · y 37-63 %) y ocupa el 20 % × 26 % de la imagen en el celular.** No se puede mover.
Arriba está el título del video (0-22 %) y abajo el rótulo «Mirar en YouTube» (78-100 %).

Con el texto centrado, **el botón tapaba el «95%» entero** y quedaba «no se vende» suelto, sin
número. Por eso el texto va en el **tercio izquierdo** y los conductores a la derecha.
Los calcos del reproductor quedaron en `Miniaturas/_fuentes/CALCO_REPRODUCTOR_*.png`.

### Lo que se construyó
| Qué | Dónde |
|---|---|
| **Pantalla de Episodios** (barra flotante de localhost → 🎬) | `src/dev/Episodios.jsx` + `app/api/episodios-local/[accion]/route.js` |
| **Fondo de miniatura por código** (sin IA ni cuota) | `tools/fondo-miniatura.py` |
| **Prueba en 8 lugares reales** | `tools/prueba-miniatura.py` |
| **Capítulos cruzando escaleta y transcripción** | `tools/publicacion-episodio.py` |

Candados de la API: los mismos del botón de publicar (404 en producción, token en memoria, sólo
nombres de casa) **más una lista blanca de programas**: del navegador sólo viaja QUÉ episodio y
QUÉ acción, nunca un comando. **Sin tope de cantidad de episodios.**

### Lo que quedó hecho con eso
- Los **tres capítulos transcritos** (02 y 03 se hicieron desde la pantalla nueva).
- Los **tres `publicacion.json`** con capítulos en minutos reales.
- **Miniaturas del CAP 01 y del CAP 03**, probadas en los 8 lugares. La del **CAP 02 tiene dos
  opciones para que elija Vic** (ese capítulo no tiene ningún número de titular).

### 🔴 Dos cosas que hay que saber
1. **La IA nunca dibuja a las personas.** Se probaron tres miniaturas enteras de Nano Banana y en
   las tres las caras estaban regeneradas (a Daniel le cambia anteojos, barba y óvalo). La IA
   hace fondo y texto; las personas salen recortadas del video. Ahora ni siquiera el fondo
   necesita IA: lo hace `fondo-miniatura.py`.
2. **El emblema NO va en la miniatura.** Medido: a 33 px es una mancha y ni a 67 px se lee. Va en
   el avatar del canal, la carátula cuadrada y el banner. Lo que identifica la serie en la
   miniatura es el `DETRÁS DEL CARTEL · EP 0X` en tipografía, que sí se lee en el celular.

### Lo que falta y es de Vic
- Elegir la opción del CAP 02 y aprobar las tres miniaturas.
- Redactar los nombres de los capítulos (hoy son los de producción).
- **Autorizar la cuenta del podcast en YouTube** con permiso de subida: hoy el botón abre Studio
  y se carga a mano. El login no lo puede hacer un programa.

---

## 🎙️ 10-12-2026 — EPISODIOS: cómo se publican, y la miniatura del CAP 01

**El detalle completo está en `MODULO_EPISODIOS.md`.** Acá solo lo que hay que saber al entrar.

### Lo que quedó decidido
- **Dos subidas, no cuatro:** el video va a **YouTube** y el audio a **Spotify for Creators**; el
  RSS de Spotify alimenta a Apple y al resto. Apple **no** se sube a mano.
- En YouTube, un podcast es una **playlist marcada como podcast** (Studio → Contenido → Playlists →
  Opciones → Añadir funciones de podcast). Sin eso **no aparece en YouTube Music**.
- **El menú de episodios se construye dentro de esta app**, solo en localhost, no en Estrategia ni
  en el Estudio (los números que sostienen la decisión están en `MODULO_EPISODIOS.md` §9).

### 🔴 Miniaturas: el reparto de tareas es fijo
**El diseño lo hace Google Stitch; la composición la hace un programa.** Yo no dibujo ni elijo
tipografías. Stitch entrega un PNG 16:9 con el texto ya puesto y el tercio derecho vacío;
`tools/miniatura-episodio.py` recorta a los conductores con RobustVideoMatting y los **incrusta**
sobre ese diseño — sin rectángulo de foto, que es lo que Vic rechazó (*"me parece muy vulgar"*).

- Vigente: `…/Detras del cartel/Miniaturas/MINIATURA_CAP01.jpg` (+ `_VISTA.jpg`, que la muestra
  **al tamaño real de YouTube**: si a 360 px no se lee, no sirve). **Falta el OK de Vic.**
- Todo lo descartado se movió a `Miniaturas/_trabajo/`. La carpeta estaba hecha un lío y Vic no
  encontraba nada (*"yo no tengo idea, vos nos armaste, no sé dónde está"*).
- ❌ **Impact y Arial Black quedan prohibidas** en esta marca: el estilo sale de las placas del
  propio video — Helvetica fina, blanco, acento rojo, mucho aire.

### Herramientas nuevas, registradas en la caja (`INDEX.json`)
| id | Qué hace |
|---|---|
| `recortar-foto` | Recorta a una persona de una foto → PNG transparente (RVM, 0 tokens, MPS) |
| `miniatura-podcast` | Candidatos del video → recorte → miniatura 1280×720 + vista de control |
| `transcribir` (ya existía) | `tools/transcribir-episodio.py`: transcripción + `.srt` + texto |

⚠️ **`nano_banana.py` sigue SIN PROBAR**: la clave de Gemini respondió HTTP 429 en los tres
modelos. El plan Gemini Pro **no** da cuota de API. Por eso la miniatura se hizo sin IA generativa.

---

## 🛡️ 28-11-2026 (noche) — CLOUDFLARE TURNSTILE: anti-spam de verdad en el formulario, ACTIVO

Vic preguntó si valía la pena cerrar el único punto débil que quedó del lote de la tarde: el
freno de avalancha y la trampa para robots del formulario (`demora`, honeypot `web`) los manda
el propio navegador, así que cualquiera que abra las herramientas de desarrollador los saltea a
mano con solo editar el JSON antes de mandarlo. Se decidió que sí, antes de que el episodio 1
traiga tráfico real.

**Hecho (commits `cc52c58`, `da3daab`, `58a7158`):**
- `src/Formulario.jsx`: widget invisible de Turnstile (`next/script` + `<div class="cf-turnstile">`
  con `data-sitekey`). La clave del sitio es pública a propósito, sale de
  `NEXT_PUBLIC_TURNSTILE_SITE_KEY`.
- `lib/consultas.js` → `esUnaPersona()`: valida el token contra Cloudflare del lado del
  SERVIDOR con `TURNSTILE_SECRET_KEY` — no se puede falsificar desde el navegador, a diferencia
  de `demora`/honeypot que quedan como señales extra, ya no como única defensa. Diseñado para
  fallar ABIERTO si la clave secreta no está cargada en el entorno (no iba a romper el
  formulario mientras se terminaba de configurar en Vercel).
- `proxy.js`: CSP ampliado para permitir `challenges.cloudflare.com` (`script-src` y
  `frame-src`), el dominio del widget.
- Vic creó la cuenta de Cloudflare y el widget con el Gmail del podcast; cargó las dos claves en
  Vercel (Settings → Environment Variables, la secreta como *Sensitive*).

**🔴 Una trampa real, para la próxima vez:** el primer Redeploy después de cargar las variables
NO las tomó — Vercel sirvió el build viejo sin Turnstile un buen rato a pesar de decir "Ready".
Se confirmó instalando **Playwright headless (Python)** en esta Mac y probando contra
`detrasdelcartel.com` en vivo: el widget no aparecía. Se descartó que fuera un bug de código
compilando y sirviendo LOCAL con las mismas claves reales (`.env.local`) — ahí sí funcionaba
perfecto. Conclusión: el problema estaba en el lado de Vercel, no en el código. Se forzó un
commit vacío (`git commit --allow-empty`) para disparar un build realmente nuevo, y recién ahí
Playwright confirmó el iframe real de `challenges.cloudflare.com` cargando con la Site Key
correcta. **Moraleja:** si una variable de entorno nueva "no toma" después de guardarla y hacer
Redeploy, no asumir que está mal cargada — puede ser el build cache de Vercel; forzar un commit
vacío antes de sospechar de la clave.

📌 Playwright (`pip`/`playwright install chromium`) quedó instalado en esta Mac — sirve para
verificar cualquier cosa que dependa de JavaScript ejecutándose en el navegador (un `curl` no
alcanza: no corre scripts), sin depender de que Vic mire la pantalla.

## 🔧 28-11-2026 (tarde) — LOTE DE ARREGLOS AUTÓNOMOS: bugs reales + SEO + seguridad de código

Vic pidió un informe de auditoría externo (SEO/AEO/GEO + código + Supabase) y, tras verificar
línea por línea cada hallazgo contra el código real (no se tomó nada por cierto sin leerlo),
pidió arreglar todo lo que se pudiera de forma autónoma antes de irse, dejando la web andando.
Commit `213adb4`, pusheado y desplegado; verificado en vivo con curl después del deploy.

**Bugs reales corregidos (los tres, confirmados en el código antes de tocar):**
- `src/Consultas.jsx` → `anotar()`: agregar una nota a una consulta "nueva" la pasaba a
  `en_curso` **sin pasar por `cambiarSituacion()`**, que es la función que exige tener un
  próximo paso. Dos caminos para la misma regla, uno sin candado. Ahora `anotar()` solo avanza
  si ya hay `proximo_paso`.
- Fechas en UTC en vez de huso de Buenos Aires (Argentina es UTC-3 fijo, sin horario de
  verano): "vencidas", el filtro "Entre fechas" y el nombre del Excel corrían mal desde las
  21:00 ART. Se agregó `diaArgentina()`.
- `ThemeToggle` en `/consultas` y `/privacidad` se llamaba sin props (`theme`, `onToggle`):
  el botón no hacía nada. Conectado a `useTheme()` en los dos.
- `lib/consultas.js` → `demasiadasEnElMinuto()`: si Supabase respondía error, no había
  `if (!r.ok)` y se interpretaba como "no hay freno" (dejaba pasar en vez de frenar). Ahora
  cierra ante la duda.

**SEO (todo verificado con curl en producción después del deploy):**
- `/privacidad` y `/consultas` heredaban el `<title>` y el `canonical` de la portada (ambas son
  `'use client'`, no pueden exportar `metadata`). Se les creó `layout.jsx` propio — a `/consultas`
  además con `robots: noindex` (una capa más sobre las 4 que ya existían, no las reemplaza).
- `lang="es"` → `lang="es-AR"` (coincide con `og:locale` e `inLanguage` del JSON-LD, que ya
  estaban bien desde el 11-10).
- `app/sitemap.js` usaba `new Date()` en cada pedido — Google ignora una fecha que cambia
  siempre. Ahora son fechas reales a mano.
- `WebSite.publisher` en `app/datos-estructurados.js` apuntaba al `PodcastSeries`, inválido en
  Schema.org (tiene que ser `Organization` o `Person`). Se agregó un nodo `Organization` y se
  corrigió la referencia.
- `favicon.ico`, `apple-icon.png` (180×180) y `manifest.js` daban 404: generados desde
  `app/icon.svg` con ImageMagick (ya instalado en la Mac), fondo blanco para el apple-icon.
  `poweredByHeader: false` en `next.config.mjs` (no anunciar el framework en la cabecera).
  `\n` final del `opengraph-image.alt.txt` eliminado.
- El enlace de Spotify daba 404 en vivo (se pegó el 21-09 antes de publicar el episodio 1).
  Vuelto a "PRÓXIMAMENTE", con el mismo mecanismo que ya usaba Apple Podcasts.

**Dependencias:** `next` 16.4.0 → 16.4.6 (parchea los 2 RCE sin autenticación que habían hecho
frenar el build hoy a la mañana) y se eliminó `eslint-config-next` (no se usaba — no hay ningún
`.eslintrc` en el repo — y traía 8 vulnerabilidades moderadas de sus dependencias). Queda 1
vulnerabilidad moderada (CPU en `postcss-selector-parser`, solo en build, no en runtime): no se
tocó porque forzaría subir Tailwind de versión mayor, más riesgo que beneficio para hoy.

**`sql/06_cierre_seguridad_28_11.sql` — Vic lo corrió a mano (28-11, tarde).** No se pudo aplicar
desde acá (el `supabase` CLI de esta Mac está logueado con la cuenta de Inmovalue, no con la del
podcast; cuentas separadas a propósito), así que Vic lo pegó él mismo en el SQL Editor. Corrige:
la política de `consulta_notas` para corregir/borrar notas ya revisa `autorizados` (antes alguien
revocado podía seguir editando sus notas viejas si conservaba la sesión de Google), y el trigger
`tocar_actualizado_en()` ya tiene `search_path` fijo (aviso del Security Linter).

**Sigue sin tocarse (necesita a Vic):**
- SPF/DMARC en Hostinger: `dig TXT detrasdelcartel.com` y `dig TXT _dmarc.detrasdelcartel.com`
  siguen vacíos. Sin acceso al panel de DNS desde acá. Registros sugeridos abajo.
- El anti-spam del formulario (`demora` y el honeypot `web` los manda el propio navegador, se
  saltean con solo mandar `demora: 5000` u omitir `web`) sigue débil de fondo — lo que se arregló
  es solo el "deja pasar si Supabase falla". Un arreglo serio pide Cloudflare Turnstile, que
  necesita una cuenta/clave que no existe todavía: no es para hoy, tampoco urgente con 0 tráfico.
- La contradicción de `/privacidad` (dice "nuestras dos cuentas personales, con verificación en
  dos pasos"; en la práctica es una sola cuenta Gmail compartida) y los backups diarios sin
  cifrar en iCloud: es una decisión de Vic (¿accesos individuales de verdad, o cambiar el texto
  para que diga la verdad?), no algo que se resuelva solo.

Detalle completo de seguridad: `SEGURIDAD.md`. Detalle del buzón: `MODULO_CONSULTAS.md`.

## 🚀 28-11-2026 — SE ABRIÓ EL SITIO A LOS BUSCADORES, antes del primer episodio

Vic: los 3 primeros episodios ya están grabados y en edición, publicación en ~10 días; no tenía
sentido seguir con el dominio cerrado sin acumular nada. Se adelantó el paso 0 de `LANZAMIENTO.md`
(que decía esperar al día del lanzamiento) con este argumento: el bloque "Muy pronto: el primer
episodio" lo carga el navegador por `useEffect` (cliente), no viene en el HTML servido — los
rastreadores de IA que no ejecutan JS (GPTBot, ClaudeBot, PerplexityBot) nunca lo ven; solo
Googlebot podía verlo al renderizar, y de forma transitoria.

**Hecho (commits `99f41bf`, `49371bf`, `5df2533`), verificado en vivo:**
- Las 3 capas de `noindex` de la portada: fuera (`app/layout.jsx`, `next.config.mjs`, `public/robots.txt`).
- **El buzón (`/consultas`) y `/api/` siguen cerrados, con sus 4 capas propias intactas** — no se tocaron.
- Se encontró y corrigió un hueco real del SEO del 11-10: **la página no tenía ningún `<h1>` en
  todo el documento.** Se cambió el `<p>` del slogan del hero a `<h1>`, mismas clases, 0 cambio visual.
- `google-site-verification` de Search Console: en vez de pedirle a Vic que descargue y suba el
  archivo de Google, se armó acá (el contenido de esos archivos es siempre
  `google-site-verification: <nombre-del-archivo>`, documentado por Google) y se publicó directo
  en `public/`. Propiedad `detrasdelcartel.com` verificada; indexación solicitada por Vic desde
  "Inspección de URLs" el mismo día. Google ya tenía la URL indexada de antes —bloqueada por el
  `robots.txt` viejo, sin poder leer el contenido—: con el sitio abierto y la indexación pedida,
  va a reemplazar esa entrada vacía por el contenido real.
- `/security-review` sin hallazgos (diff de solo metadatos de indexación, sin lógica).
- 🟡 Al compilar, Next avisó una vulnerabilidad de seguridad conocida en la versión instalada
  (16.4.0). No se tocó para no mezclarlo con este cambio: pendiente aparte.
- **Pendiente nuevo, anotado por Vic como "dentro del plan" (no urgente):** hoy nadie se entera
  cuando llega una consulta del formulario — no hay mail, Telegram ni push, solo entrar a
  `/consultas` a mirar. Se definió el cómo (no se construyó): bot de Telegram PROPIO del podcast
  (separado del "Valu" del ecosistema, para no romper el aislamiento de cuentas), grupo
  "Detrás del Cartel — Avisos" con Vic + Daniel. Falta confirmar si Daniel usa Telegram. Detalle:
  `MODULO_CONSULTAS.md` → Pendientes.

Detalle completo de la decisión de abrir antes del lanzamiento: `LANZAMIENTO.md` (tiene su propio
aviso arriba). Detalle de seguridad actualizado: `SEGURIDAD.md`.

## 🗄️ 20-10-2026 — SUPABASE: DESDE EL 30-OCT, UNA TABLA NUEVA NACE SIN ACCESO HASTA QUE SE LE DA `GRANT`

Aviso oficial de Supabase (mail del 20-oct). Por seguridad: pasa de «abierto salvo que lo cierres» a «cerrado salvo que lo abras», para que una tabla con datos no quede expuesta por descuido.

- **No afecta:** las tablas que ya existen conservan sus permisos y siguen accesibles por la Data API.
- **Afecta desde el 30-oct (proyectos existentes):** (1) toda tabla NUEVA en `public`; sin `GRANT`, supabase-js / PostgREST / GraphQL devuelven `permission denied` (42501) con la sentencia a correr, **también para `service_role`** (`createAdminClient`); (2) todo esquema recreado desde migraciones (`supabase db reset`, branch de preview, proyecto nuevo o restore por migraciones). Un restore por dump de PostgreSQL conserva los permisos.
- **Regla:** el `GRANT` va en la MISMA migración que crea la tabla. `service_role` siempre; `authenticated` solo si la app usa login con ese rol; `anon` SOLO si la tabla debe ser pública (ej. datos del Pulso que lee la web). **Tablas con datos de clientes (`contactos`, `actividades`, `com_*`): solo `service_role`.** RLS sigue aplicando aparte, pero no es el único candado.
- **Pendiente (no urgente, no aplicado):** relevar qué migraciones crean tablas sin `GRANT` para saber qué se rompería en un reset. Hecho en el relevamiento del 20-oct: ver línea «Esta app» abajo.
- Fuente de verdad del ecosistema: `AppEcosystem/protocol/17_BASE_COMPARTIDA.md` (sección «Grants desde el 30-oct-2026»).
- **Esta app:** usa un proyecto Supabase PROPIO (`wdvvsrikmyorfiimqrkk`), distinto del de Inmovalue. La regla del 30-oct aplica igual a ese proyecto: cualquier tabla nueva (p. ej. de episodios) necesita su `GRANT`. Sin migraciones en el repo: se crean a mano, no olvidar el `GRANT`.

---

## 🔧 11-10-2026 (tarde) — LOS 6 MAJORES QUE FALTABAN DEL ECOSISTEMA

Se cerró la actualización de versiones: `typescript`, `eslint`, `better-sqlite3`,
`framer-motion`, `lucide-react` y `puppeteer`. Después de esto
`bash _scripts/versiones.sh revisar` dice **«TODAS LAS APPS COINCIDEN CON EL MANIFIESTO»**.

🔴 **TypeScript queda en la 6.0.3 y NO en la 7, que es la última. No es atraso.**
`typescript-eslint` —la pieza que le permite a eslint entender TypeScript, y que trae
`eslint-config-next`— declara `"typescript": ">=4.8.4 <6.1.0"`: **no acepta la 7**. El
motivo de fondo es que la 7 es el compilador reescrito en Go y salió **sin API de
programación** (llega en la 7.1). Comprobado que Next 16 sí compila con la 7 (probado en
dueno-vende-app: 679 ms de chequeo de tipos) — **el freno es el lint, no Next**. Se
destraba cuando typescript-eslint suba su tope. Anotado en `_scripts/versiones.json`.

🔴 **CADA TIPO DE PAQUETE TIENE SU PROPIA PRUEBA. `npm run build` sólo sirve para los
invisibles.** Un build en verde no dice nada de si una base abre, de si un PDF sale bien
o de cómo se ve una animación. Lo que se usó en cada caso está abajo.

### Qué cambió en esta app

`typescript` → 6.0.3. **Nada más.** `lucide-react` ya estaba en 1.55.0 desde la migración de
la mañana, y no usa `eslint` declarado, ni `better-sqlite3`, ni `framer-motion`, ni
`puppeteer`.

### Un detalle que quedó anotado de esta app

Declara `eslint-config-next` **pero no `eslint`**, y no tiene ni script `lint` ni archivo de
configuración. O sea: **esa dependencia no la usa nadie**, sólo arrastra un árbol de
paquetes (eslint 9, typescript-eslint y compañía) en cada instalación. Sacarla es una
limpieza pendiente, no urgente. (A `inmovalue-brain-app` le pasa lo mismo.)

### Sigue siendo la única excepción declarada del ecosistema

**Tailwind 3.4.19.** Se probó la 4 el 11-10 por la mañana y **se revirtió**: compilaba
perfecto pero **movía el diseño** (la home crecía 31 px y cambiaba el 6,9% de los píxeles en
la versión celular). La capa de compatibilidad oficial no alcanzó. Encontrar y compensar
cada default nuevo es una tarea propia, no un apéndice de una actualización.

### Probado

`npm run build` completo · `/` y `/privacidad` en 200 · y **detrasdelcartel.com responde
200 en vivo**.

### Publicado

**Sin cambios pendientes**: el commit local y el publicado son el mismo (`4530b8f`). El
sitio sigue **cerrado a los buscadores** a propósito — para abrirlo, la lista está en
`_Documentacion/LANZAMIENTO.md`.

---

## 🔴 EL SITIO ESTÁ CERRADO A GOOGLE, A PROPÓSITO

Está en internet y funciona —`https://detrasdelcartel.com`—, pero **no aparece en las
búsquedas**. Es una decisión, no un olvido: si Google entrara hoy, indexaría una página que dice
«Muy pronto: el primer episodio», y eso queda guardado semanas aunque después se cambie.

👉 **El día que se lanza, la lista completa de qué tocar está en [`LANZAMIENTO.md`](LANZAMIENTO.md).**
Son tres cosas que se abren y cuatro que **no se tocan nunca** (las que mantienen el buzón fuera
de Google, donde hay consultas de personas con nombre, mail y teléfono).

---

## 🔴 11-10-2026 — MIGRADA DE VITE A NEXT 16. VERIFICADA, **SIN PUBLICAR**

| | Antes | Ahora |
|---|---|---|
| Motor | Vite 5.4.21 | **Next 16.4.0** (App Router) |
| React | 18.3.1 | **19.3.0** |
| lucide-react | 0.344.0 | **1.55.0** |
| tailwindcss | 3.4.19 | 3.4.19 — **a propósito** (ver abajo) |
| Vulnerabilidades críticas | 0 | 0 |

### Qué se ganó, medido

El HTML que recibe un buscador —o una IA que cita páginas— pasó de una página **vacía** que se
rellenaba después en el navegador, a **30.843 bytes con 2.708 caracteres de texto real**. Era el
único motivo de la migración y es verificable: `curl` a la portada y leerla.

### Por qué AHORA, y por qué mi recomendación anterior estaba mal

Hasta esta misma mañana este archivo decía **«Recomendación: NO migrarla a Next»**. El argumento
era que la app no usaba nada de lo que Next aporta, y lo sostenía citando su propia
`ARQUITECTURA_APP.md`: *«sin base de datos, sin login, sin formularios»*.

🔴 **Esa frase estaba vieja y yo la repetí sin verificarla.** Desde el 27-09 la app tiene base de
datos propia (Supabase), login con Google y un formulario que recibe consultas de personas. Lo
marcó Vic. Es exactamente el caso que el propio texto daba como condición para migrar — ya se
había cumplido y nadie lo había actualizado.

**La lección no es «me equivoqué en esta app»:** es que la documentación describe el día en que
se escribió, y una recomendación que se apoya en ella sin mirar el código hereda su fecha. La
regla del ecosistema (relevar desde el código, no desde la doc) existe por esto, y acá la violé
citando un documento que yo mismo tenía a mano para comprobar.

El segundo argumento, el del momento, lo puso Vic: *«la aplicación no está en uso en este
momento, pero sí lo va a estar, entonces yo creería que el momento es ahora y antes de que
quizás crezca más»*. Es correcto: migrar cuesta menos cuanto menos hay.

### Tailwind se queda en 3, y no es por olvido

Pasar a 4 se probó y **se volvió atrás**. Compilaba perfecto, pero la comparación píxel a píxel
mostró el encabezado 31 px más alto (6,9 % de los píxeles distintos), y el parche oficial de
compatibilidad de bordes no alcanzó porque esta app define los colores de borde a mano. Es una
tarea aparte, de unas 2 h, con su propia verificación.

### 🔴 CUATRO COSAS QUE COMPILABAN PERFECTO Y NO FUNCIONABAN

Ninguna dio un error. Van anotadas porque son la clase de falla que vuelve:

1. **La CSP dejaba la página muerta.** Next escribe 3 programas DENTRO del HTML. Con la regla que
   tenía la app (`script-src 'self'`) el navegador los bloquea: **las capturas salían idénticas
   y la página no respondía a nada.** La salida fácil era permitir programas sin firma
   (`'unsafe-inline'`), que es el agujero más explotado que existe. En vez de eso, `proxy.js`
   los firma con un número al azar por visita. Eso obliga a armar la página en cada pedido: de
   ahí el `force-dynamic` de `app/layout.jsx`. **No borrar ninguna de las dos piezas sin leer la
   otra.**
2. **El endpoint del botón de publicar no existía.** Se llamaba `__publicar`, y **Next ignora por
   completo las carpetas que empiezan con guión bajo.** Compilaba sin una queja y devolvía 404.
   Ahora es `publicar-local`.
3. **El atajo de Vic (`start.command`) fallaba al arrancar:** le pasaba a Next banderas de Vite
   (`--strictPort`, que en Next no existe). El puerto ahora va en el `dev` de `package.json`,
   en un solo lugar.
4. **Tailwind buscaba las clases en `./index.html`**, que ya no existe. Una clase usada sólo en
   `app/` no habría generado estilo, sin ningún error.
5. **La portada daba error 500 en desarrollo, y compilada andaba bien.** El simulador de
   dispositivos leía el ancho de la ventana en el primer dibujado; con Vite la página se armaba
   **siempre** en el navegador, con Next se arma primero en el servidor, donde no hay ventana.
   🔴 **Esta no se veía al compilar:** en producción esa barra está apagada y nunca se dibuja, así
   que el compilado y las 6 capturas salían perfectos. Fallaba sólo en desarrollo, que es
   justamente el modo en el que Vic abre la app. **De acá en más se verifican los dos modos.**

### 🔴 Y lo que habría roto la PUBLICACIÓN

El panel de Vercel tiene este proyecto como **framework Vite, salida `dist`**. Next no produce
`dist`: Vercel habría compilado bien y después no habría encontrado qué publicar — sin un error
de código en el registro. Lo arregla `vercel.json` desde el repositorio (`framework: nextjs` +
`outputDirectory: null`), que manda sobre el panel. El detalle: `../LEEME_vercel.json.md`.

### Una de seguridad que la migración traía de regalo

Vite escuchaba sólo en localhost por su cuenta. **Next, si no se le dice, escucha en todas las
interfaces:** la app habría quedado visible para cualquiera en la red donde esté la Mac, y
encima choca con el `tailscale serve` que ya tiene tomado el 5173. Los dos comandos llevan
`-H 127.0.0.1`.

### Cómo se verificó (no es «parece andar»)

- **6 capturas** —portada, buzón y privacidad, en escritorio y celular— contra lo que está
  publicado hoy: **0 píxeles de diferencia** en las seis.
- **Las 33 pruebas** del feed de YouTube.
- `/api/episodios` devuelve **lo mismo que producción**.
- El **formulario**: guardó una fila real en Supabase y se borró. Los 4 frenos anti-robot siguen
  puestos (campo trampa, menos de 3 segundos, mail con copia oculta, privada sin contacto).
- La fila anónima quedó **sin nombre, sin mail, sin teléfono, sin zona y sin origen**.
- El **login con Google** llega hasta la pantalla de Google con el `client_id` correcto. Apretar
  el botón y entrar es lo único que queda para Vic.
- **La prueba que importaba:** que la página despierte. Un botón de verdad despliega el
  formulario (0 → 11 campos), sin bloqueos de CSP ni errores de JavaScript.
- Los **candados del botón de publicar**, uno por uno: 404 en producción, 403 sin token, 403 con
  token y origen ajeno, 403 con token inventado, y se niega a publicar sin la constancia del
  `/security-review` **sin tocar el repositorio**.

### 🟡 LO QUE FALTA, Y ES DECISIÓN DE VIC

🔴 **Publicar.** Producción está en `f0e3f25` (28-09) y hay **11 commits locales sin subir**,
incluida la subida de Vite 5→8 / React 18→19 y toda la migración. El botón pide antes la
constancia del `/security-review`, que hay que correr sobre estos cambios.

Dos cosas más, chicas:

- **`favicon.ico` da 404** — ya daba 404 en producción, no lo trae la migración. Hay un
  `public/logo.png` que podría servir de icono; cambia lo que se ve en la pestaña, así que se
  consulta antes.
- 🔴 **Las variables en Vercel tienen los nombres de Vite, y eso ROMPIÓ el buzón en producción.**
  Cada herramienta usa su propio prefijo para marcar qué variables pueden viajar al navegador:
  Vite usaba `VITE_`, Next usa `NEXT_PUBLIC_`. Al compilar en Vercel,
  `NEXT_PUBLIC_SUPABASE_URL` no existía y `/consultas` mostraba **«Falta configurar Supabase»**
  en lugar del botón de Google. **En la Mac funcionaba** —el archivo de claves local tiene los
  dos nombres—, así que la falla **sólo existía en internet** y apareció recién al publicar.
  `lib/consultas.js` ya aceptaba los dos nombres, pero eso cubre al servidor: el navegador
  recibe lo que se le grabó al compilar y sólo se graban las `NEXT_PUBLIC_`. **Resuelto** con un
  puente en `next.config.mjs` (bloque `SUPABASE_PARA_EL_NAVEGADOR`), probado compilando con
  **sólo** los nombres viejos presentes: la URL y la clave pública quedan grabadas y la clave
  secreta aparece 0 veces en el compilado.
  📌 **Limpieza pendiente:** renombrar las dos variables en el panel de Vercel y borrar ese
  bloque. Requiere la cuenta del podcast; la herramienta de Vercel de esta Mac está con la
  cuenta de Inmovalue y no llega a ese equipo.
- 🔴 **La lección, que vale más que el caso:** lo que se graba al compilar sólo se puede
  comprobar **compilando en las condiciones del lugar donde se publica**. Acá el archivo de
  claves local tenía los dos nombres y tapaba la falla. La prueba buena fue dejar únicamente
  los nombres que hay en Vercel y volver a compilar.

---

# HANDOVER — Detrás del Cartel

> Última actualización: **2026-12-10**. Se sumó `MODULO_EPISODIOS.md`: cómo va un episodio del archivo editado a YouTube y a Spotify (Apple se alimenta del RSS, no recibe subidas). Indexación (Search Console, sitemap, robots) y ajustes de la landing: ver más abajo. Antes, 27-09: Se sumó el **módulo de consultas** (formulario que guarda en base + buzón privado `/consultas`): ver `MODULO_CONSULTAS.md`. Frecuencia: cerrado sin acción (pendiente 2). La bitácora anterior está en el historial de git.
> App **INDEPENDIENTE** del ecosistema Inmovalue: no comparte repo, base, cuentas ni credenciales. Solo cumple las mismas reglas de seguridad.
> Documentos hermanos: **`MODULO_EPISODIOS.md`** (cómo se publica un episodio: las DOS subidas, capítulos, herramientas) · `MODULO_CONSULTAS.md` (formulario + buzón + su seguridad) · `PLATAFORMAS.md` (cada cuenta, IDs y trampas) · `ARQUITECTURA_APP.md` · `SEGURIDAD.md` · `RUNBOOK.md` (operación y día de lanzamiento) · `../src/assets/logos/LEEME.md` (inventario de logos).

## 🚨 ZONA PROHIBIDA
- **Directorio prohibido de iCloud (carpeta "C"):** ningún proceso lo toca (regla global de Vic).
- **NO usar las cuentas del ecosistema** (GitHub/Vercel/Supabase de Inmovalue) ni las personales de Vic para esta app. Cuentas propias del podcast (ver `PLATAFORMAS.md`).
- **NO conectar esta app a ninguna base de datos de otros proyectos.** Si necesita base, una propia.
- Nunca subir `.env`, claves, tokens ni datos de personas al repo. **La clave de YouTube vive SOLO en Vercel.**
- 🔴 **La clave SECRETA de Supabase (`SUPABASE_SECRET_KEY`) saltea todos los permisos de la base.** Solo en Vercel y en `.env.local` (que está en `.gitignore`). Nunca al navegador, nunca al repo, nunca a un chat. La `publishable` sí puede andar suelta.
- 🔴 **`/consultas` y la base tienen datos de personas** (nombre, mail, teléfono, y casos: herencias, divorcios). Antes de tocar cualquier cosa de ese módulo, leer `MODULO_CONSULTAS.md`.
- **`/security-review` antes de CADA deploy** (regla fija de Vic). Hecho 5 veces (la última el 22-09, antes del deploy del pie `dd4fe38`, sin hallazgos).
- **No modificar código ni publicar sin OK de Vic.** Proponer primero, mostrar en `localhost:5173`, recién ahí publicar. Lección del 20-09: cuando Vic pidió cambiar un TEXTO, se rediseñó el bloque por iniciativa propia y hubo que deshacerlo.
- **NUNCA transcribir IDs o enlaces desde una captura de pantalla** (Lección del 21-09: al copiar a mano el ID de Spotify confundí una "l" minúscula con una "I" mayúscula; el botón de la web habría quedado roto incluso con el programa publicado). Pedir siempre que Vic **copie y pegue el texto**, y comparar carácter por carácter.

## ESTADO ACTUAL — histórico (21-09-2026, noche)

> ⚠️ Lo de acá abajo describe el estado de SEPTIEMBRE y se conserva como historia. El estado
> vigente es el bloque del 11-10-2026, al principio de este archivo. En particular: **ya no es
> cierto que producción sea igual al código local.**

### Producción = local (era cierto el 22-09; **dejó de serlo**: ver el bloque del 11-10)
Producción (`https://detras-del-cartel.vercel.app`) está al día con `main`; último cambio de código: **`dd4fe38`** (pie corregido). Antes, el deploy 1 fue `e8aacba`. Se subieron: fondo **crema** de la tarjeta de portada en modo día · corrección **404 → lista vacía** en la API · enlace de **Spotify** activo · documentación. **Verificado en vivo:** página HTTP 200 · `/api/episodios` → **HTTP 200 `{"ok":true,"episodios":[]}`** (antes daba 502: **el fix quedó confirmado**) · CSP/HSTS/`noindex` presentes · 0 violaciones de CSP y 0 recursos rotos en modo día y noche · sin desborde a 1280 px · el JS publicado contiene el enlace de Spotify correcto y 0 ejemplos/0 claves · el CSS publicado tiene la regla del crema. Tarjeta de Spotify **activa** (lleva a "no encontrado" hasta publicar el 1.er episodio); tarjeta de Apple "Próximamente".

### 🆕 MÓDULO DE CONSULTAS (27-09-2026) — PUBLICADO Y FUNCIONANDO
El `mailto:` de "Proponé un tema" se reemplazó por un **formulario que guarda en una base
propia del podcast** (Supabase `detras-del-cartel`, proyecto `wdvvsrikmyorfiimqrkk`), y se
sumó **`/consultas`**: el buzón privado con login de Google, seguimiento por situación y
próximo paso, bitácora por consulta, etiquetas de tema, papelera y exportación a Excel.
Detalle completo, decisiones y pruebas de seguridad en **`MODULO_CONSULTAS.md`**.
**Publicado y verificado en vivo el 27-09:** el formulario guarda de verdad, `/consultas` entra
con la cuenta del proyecto y una cuenta ajena ve "esta cuenta no tiene acceso". Base limpia
(se borraron las consultas de prueba), registros nuevos apagados en Supabase y política de
privacidad en `/privacidad`. **Los dos entran con la MISMA cuenta** (la del proyecto): no se
suma a Daniel aparte, con el costo de que la bitácora no distingue quién anotó qué.

### 🔎 Indexación y landing (2-12-2026) — publicado y verificado
**Search Console** (propiedad `https://detrasdelcartel.com/`, verificada por archivo en
`public/`, cuenta del podcast):
- La portada figuraba como **"Se ha indexado aunque un archivo robots.txt la tenía bloqueada"**:
  Google la metió en el índice el 26-11 **sin poder leerla**, con último rastreo del 11-10 —
  anterior a la apertura del 28-11. Por eso no aparecía en las búsquedas.
- **Sitemap enviado el 2-12** (antes no lo estaba): estado *Correcto*, 2 páginas descubiertas.
  Validación de la corrección **iniciada el 2-12**: 1 pendiente, 0 errores. Ahora hay que
  esperar a que Google vuelva a pasar (de días a dos semanas); no hay nada más que apretar.
- Bing todavía no lo tiene (consultado el 2-12).

**🔴 La lección del robots.txt, que vale para siempre:** `Disallow` le prohíbe a Google LEER la
página, y el `noindex` viaja DENTRO de la página. Bloquear algo por robots.txt es lo que impide
que se desindexe: Google nunca ve el cartel y puede listar la dirección igual si alguien la
enlaza. Por eso el 2-12 se sacó `Disallow: /consultas`: ahora los buscadores entran, leen el
noindex (cabecera + página) y lo excluyen en firme. Lo único que ven es el botón de entrar.
A los rastreadores de IA (GPTBot, ClaudeBot, PerplexityBot, Google-Extended, Applebot-Extended,
CCBot, Bytespider, Amazonbot, meta-externalagent) se los bloquea por nombre, porque a ellos el
noindex no los obliga. Al sitio público sí entran, a propósito: que citen el podcast sirve.

**Landing, cambios de Vic ese día:**
- **TikTok** como canal (`@detrasdelcartelpodcast`, confirmado por él), con logo propio.
- **Dos bloques separados**, arriba y en el pie: `ESCUCHANOS EN` (Spotify, YouTube, Apple) y
  `SEGUINOS EN` (Instagram, TikTok). Antes era uno solo titulado "Escuchanos" con Instagram
  adentro, donde no se escucha nada. Los dos usan **la misma grilla de 3**, así las de abajo
  quedan alineadas con las de arriba y el lugar libre espera la red que venga.
- En **celular van en una sola fila**, con el logo arriba y el nombre debajo (al lado no entra
  "Apple Podcasts"), todas del mismo alto.
- En el pie, **los cuatro logos siempre visibles y en color**; los que no tienen enlace, apenas
  más tenues y sin clic. Decisión de Vic por sobre la propuesta de esconderlos.
- **El último episodio subió**: va antes de los canales. Primero el contenido, después las
  plataformas.
- **Modo noche por defecto** en celular y computadora, sin mirar el modo del dispositivo. Se
  renovó el nombre con que se guarda la preferencia (`dc-theme-2`) para descartar las
  elecciones viejas: quien tenía "claro" recordado seguía viendo la web clara y parecía que el
  cambio no funcionaba. 🔴 Al cambiar un valor por defecto que se recuerda en el navegador, hay
  que renovar el nombre o el cambio no se ve.

**Medido y descartado:** la portada se sirve sin caché (`force-dynamic`) porque `proxy.js` firma
los scripts con un número al azar por visita. Se midió: el primer byte tarda 0,3 s contra 0,14 s
de un archivo estático. **No se toca**: sacar esa firma para ganar 150 ms obligaría a permitir
scripts sin firma en la política de seguridad.

**Herramienta nueva:** `tools/search-console.py` lee la indexación desde la terminal. Le falta
que alguien cree credenciales OAuth en el Google Cloud **del podcast** (ver su cabecera); con el
token de Inmovalue no se puede, y usarlo cruzaría las cuentas que esta app mantiene separadas.

### 🚀 DEPLOY 2 PENDIENTE (solo el enlace de Apple)
**Cuándo:** cuando se haya publicado el primer episodio y se haya enviado el programa a Apple (Apple asigna el número al enviar). **Qué:** pegar el enlace de Apple en `siteConfig.channels` (`id: "apple"`, campo `url`). **Cómo:** `npm run probar` (33 OK) → `npm run build` → `/security-review` → `git push origin main` → verificar en vivo (tarjeta de Apple activa y enlace correcto; `/api/episodios` con el episodio). Detalle en `RUNBOOK.md` → "Día de lanzamiento".

### Lo que falta de Apple (para pegar en la web)
El **enlace de Apple no existe todavía**: el número lo asigna Apple **al enviar el programa**, y para enviarlo hace falta el feed con ≥ 1 episodio. Es UN solo enlace para todo el programa (`https://podcasts.apple.com/ar/podcast/id<NÚMERO>`); los episodios nuevos aparecen solos. Apenas se envíe, pedir a Vic el número (o el enlace copiado del navegador) y pegarlo **sin esperar la aprobación**.

### Enlaces de acceso rápido (guardados a pedido de Vic, 21-09)
- **Apple Podcasts Connect (lista de programas):** https://podcastsconnect.apple.com/my-podcasts
- **Spotify for Creators → Distribución (feed RSS y plataformas):** https://creators.spotify.com/pod/show/1ksoLOg5L9V1VlKSNnZz2b/podcast/distribution
- **Spotify for Creators (inicio del programa):** https://creators.spotify.com/home
- **Enlace público del programa en Spotify (ya pegado en la web):** https://open.spotify.com/show/1ksoLOg5L9V1VlKSNnZz2b (da "no encontrado" hasta publicar el 1.er episodio)
- **Web publicada:** https://detras-del-cartel.vercel.app · **API:** https://detras-del-cartel.vercel.app/api/episodios
- **Canal de YouTube:** https://www.youtube.com/@detrasdelcartelpodcast · **Instagram:** https://www.instagram.com/detrasdelcartelpodcast/ (privada)
- **Repo:** GitHub `detrasdelcartelpodcast-rgb/detras-del-cartel` (privado)

### Qué hay hecho en la web (todo verificado)
| Bloque | Estado |
|---|---|
| Menú (mini logo, nombre, "Escuchar" → baja al episodio, día/noche) | ✅ |
| Portada: emblema cobrizo + "EL LADO B DEL MERCADO INMOBILIARIO" + texto (tarjeta crema en modo día) | ✅ en producción |
| Dónde escucharnos: YouTube, Instagram y Spotify activos; Apple "Próximamente" | ✅ / 🟡 (Apple espera el enlace) |
| **Último episodio automático desde YouTube** | ✅ probado en vivo: público → apareció solo; privado → desapareció (~5 min de caché) |
| Mito o realidad (texto fijo) | ✅ (redactado por Claude; lo valida Vic) |
| Los Conductores: fotos, bios, franja y "Juntos" | ✅ (Daniel debe validar) |
| Episodios anteriores (automático desde el 2.º video) | ✅ sin datos reales todavía |
| **Escribinos**: formulario con 3 caminos (programa / privada / anónima) que guarda en base | ✅ 27-09, sin publicar (ver `MODULO_CONSULTAS.md`) |
| **`/consultas`**: buzón privado con login de Google, bitácora, filtros, papelera y Excel | ✅ 27-09, publicado |
| **`/privacidad`**: política de privacidad, enlazada desde el pie y desde el formulario | ✅ 27-09 |
| Pie · Barra inferior del celular · Modo día/noche · `noindex` · Headers de seguridad | ✅ |

**Localhost:** mismo código + barra flotante de dispositivos (solo dev) + `?demo=1` (episodios de ejemplo) + `?produccion=1` (vista "en construcción").

### Plataformas (resumen; detalle y trampas en `PLATAFORMAS.md`)
- **Spotify for Creators:** programa creado y configurado, **sin ningún episodio publicado a propósito** (recién es público al publicar el 1.º; el feed RSS nace ahí). Portada `~/Downloads/portada-podcast-2000x2000-margen.jpg`.
- **Apple Podcasts Connect:** cuenta activa, tipo Particular, **lista vacía**; gratis por RSS.
- **YouTube:** canal armado, banner y descripción cargados; video de prueba `lfogKQdhBMc` en **Privado**.
- **Instagram:** privada. **Dominio `detrasdelcartel.com`:** estacionado en Hostinger, sin conectar. **Google Cloud:** proyecto + clave (restricción por confirmar).

## 🎯 OBJETIVO Y CRITERIOS (decisiones de Vic)
- **Landing de un PODCAST con el MÍNIMO mantenimiento posible.** Todo lo que cambia solo (episodios, contador, fechas) se lee de YouTube; lo escrito a mano es lo mínimo (textos fijos + el "Mito").
- **Esta web INFORMA, no ofrece servicios.** Los servicios de Vic y Daniel viven en sus propias webs. Nada de "te acompaño / te ayudo / auditoría gratuita". Evitar "tasar/tasación", "avisos" (decir "oferta"), "gratis" (decir "sin costo"), acusaciones o alusiones a colegas ("hay de todo" va implícito).
- **Ancho / formato (Vic, 21-09): UNA sola columna centrada de ~900 px (`max-w-4xl`) en celular, tablet y computadora. NO hacer un formato distinto para escritorio** (es lo habitual en webs de podcasts y lo más simple de mantener). Ya se evaluó y se descartó reorganizar para pantallas grandes.
- **Voz:** segunda persona, voseo, cálida, sin títulos colgados. Los conductores son contadores analíticos; matiz: Daniel = mercado y datos (además corredor inmobiliario), Víctor = negociación y finanzas (consultor inmobiliario). Las dos bios deben ocupar el MISMO espacio (2 líneas + 2 de destacado).
- **Idea rectora:** una casa no es un producto de consumo masivo; se decide con emoción y se justifica con razón. **"Detrás del cartel" = el lado B del mercado inmobiliario.**
- **Oyente tipo:** quien va a vender (familia que crece / que se achica), quien invierte y teme dejarse llevar, herederos que no saben si vender o alquilar; en todos, desconfianza hacia el mercado. Los oyentes proponen temas y se desarrollan en episodios.
- **Mismo logo en todos lados** (la rotación de logos se descartó). Emblema cobrizo con "EN VENTA" y "REAL ESTATE PODCAST" tal cual (decisión de Vic). Para tamaños chicos (menú, favicon, marca de agua) se necesita una versión simple.

### Textos aprobados por Vic (se editan en `siteConfig` de `src/App.jsx`)
- **Portada:** "EL LADO B DEL MERCADO INMOBILIARIO" / "Tips y casos reales, en primera persona. Lo que hay detrás del cartel, explicado sin vueltas."
- **Conductores:** etiqueta "DETRÁS DEL MICRÓFONO", título "Los Conductores", subtítulo "Una forma distinta de contar el mercado inmobiliario: con empatía y con oficio en las negociaciones difíciles." Franja: "+20 años acumulados asesorando y auditando operaciones, con mirada financiera: para decidir con datos y más certeza, no con presentimientos. No lo tomamos a la ligera: sabemos que lo que está en juego es tu patrimonio." (No repetir esto en otros bloques.)
- **Bios:** Daniel "Contador y corredor inmobiliario. Escucha cada caso antes de opinar y lo explica con datos." + "En cada episodio traduce los números del mercado a lenguaje claro." · Víctor "Contador y consultor inmobiliario. Escucha cada caso antes de opinar y lo analiza con números." + "En cada episodio explica cómo se negocia una operación y qué hay detrás de cada cifra."
- **Juntos** (recuadro único, formato aprobado; NO dos columnas ni preguntas/respuestas): "Sabemos que te mudás pocas veces en la vida y que hay mucho en juego: una familia que creció, una herencia, un cambio de vida, una inversión que da miedo. Se decide con emoción y después se justifica con la razón. Acá hablamos de las dos cosas, con información clara y tips para que lo transites con la mayor certeza posible. Por eso te contamos, en primera persona, todo lo que hay DETRÁS DEL CARTEL…" + etiquetas (precio, negociación, papeles, herencias, inversión, miedo, frustración, malas experiencias, desconocimiento, desconfianza, procrastinación).
- **Proponé un tema:** "¿Qué querés que hablemos en el podcast?" + botón "Contanos tu caso" (`mailto:` con asunto y cuerpo prearmados).

## ⚙️ CÓMO SE ACTUALIZA SOLO (episodios)
`Vercel /api/episodios` → YouTube Data API v3 (clave `YOUTUBE_API_KEY`) → caché 5 min → `src/Episodios.jsx`. Muestra videos **públicos e insertables** del canal (máx. 12). Título `#5 · Algo` → "Nº 5". **Resumen = las 2 primeras líneas de la descripción del video** (escribir ARRIBA 2 líneas propias y DEBAJO el texto fijo del canal). Muestra la duración ("fecha · 0:11": es la DURACIÓN, no la hora). Si la API falla o falta la clave, cae al feed público (`videos.xml`), que YouTube rompió el 1-3 sep 2026; si todo falla → "Muy pronto". Un video privado o no listado NO aparece (a propósito). Detalle técnico en `ARQUITECTURA_APP.md`.

## 🔴 TRAMPAS Y LECCIONES
- **Un dato de afuera que termina dentro de una dirección hay que CODIFICARLO, aunque "ya esté validado".** El 27-09 la validación del mail dejaba pasar `victima@mail.com?bcc=otro%40evil.com`: al responder desde el buzón, el correo salía con copia oculta a un tercero. Lo encontró `/security-review`, no las pruebas. Vale para `mailto:`, `https://` y `tel:`.
- **En Supabase, "Allow new users to sign up" hay que dejarlo PRENDIDO hasta el primer ingreso de cada uno**: el usuario se crea recién al entrar la primera vez. Si se apaga antes, te rechaza a vos mismo.
- **Esconder una dirección no es seguridad.** `/consultas` puede ser adivinable: lo que protege es que la base no le entrega filas a quien no está en `autorizados`. El `noindex` es higiene, no candado.
- **IDs y enlaces: nunca transcribirlos desde una captura** (I mayúscula / l minúscula / 1 / O / 0 se confunden). Ver "Zona prohibida".
- **La traducción automática de Chrome rompe los formularios de Spotify y de Apple** (botones "Siguiente"/"Guardar" que no responden o dan "Algo salió mal"). Apagarla ("Mostrar original") y recargar.
- **Código que entrega Stitch/Gemini "en React/SVG" NO es fiel al diseño** (es una recreación imprecisa). La fuente de verdad es la IMAGEN. En Stitch: Exportar → `.zip` → `screen.png` (1024 px, sin transparencia; siempre se llama igual: renombrar).
- **Las imágenes pegadas en el chat NO quedan en disco.** Pedir siempre el archivo (Descargas + ruta).
- **Un canal sin videos públicos hace que la API de YouTube (`playlistItems`) conteste 404.** Corregido (lista vacía); confirmar en vivo tras el deploy.
- **Fotos de conductores, logos y portadas sin uso** viven en `src/assets/`; un plugin de `vite.config.js` descarta del build las imágenes que ningún código publicado usa (verificado en ambos sentidos).
- **Datos de ejemplo del prototipo** (`?demo=1`) van envueltos en `import.meta.env.DEV`: no viajan a producción.
- **Colores:** en secciones nuevas usar SIEMPRE los colores del tema (`bg-card`, `text-fg`, `text-muted`, `border-line/10`, `text-accent`…), nunca `text-white` ni hex fijos.
- **Caché:** los cambios en YouTube tardan hasta ~5 min en verse (y hasta 1 h de dato viejo si YouTube falla).
- **Puerto 5173:** si otro proyecto Vite lo ocupa, `start.command` falla por `--strictPort`.
- **Vercel Hobby es solo para uso no comercial.**
- **No usar el iPhone personal para aceptar términos de Apple** (cambia la cuenta de compras del teléfono).

## 🟡 PENDIENTES (por prioridad)
0. **Deploy 2** (ver arriba): solo el enlace de Apple, cuando exista. (El deploy 1 —crema, fix de la API y enlace de Spotify— ya está hecho.)
1. **Confirmar la restricción de la clave** de Google Cloud (solo "YouTube Data API v3") y el 2FA de la cuenta de Vercel; sumar un 2.º teléfono de confianza a la cuenta de Apple.
2. ~~**Decidir la frecuencia**~~ **SIN ACCIÓN (Vic, 27-09-2026).** La frecuencia prevista es **quincenal** (12 episodios en 6 meses, 20-25 min) y **no hay nada que corregir**: la única frase publicada es "Nuevos **episodios** todos los meses" —en el banner del canal y en la última línea de la descripción de YouTube—, que **está en plural y significa "todos los meses hay episodios nuevos"**, no "uno por mes". Es compatible con quincenal. Decisión: **dejarla así**, sin decir "cada 15 días" (el banner es una imagen: comprometer un ritmo por escrito antes de arrancar ata sin necesidad). La web NO menciona frecuencia en ningún lado (verificado). La contradicción "todos los meses"/"cada semana" existe solo en `src/assets/banners/banner-youtube-v2.jpg`, que **no está publicado**; el subido al canal (2560×1440) tiene solo la línea plural.
3. **Grabar el primer episodio** (recomendado: 2-3 juntos, o un tráiler de 30-60 s). Subir a Spotify (audio; video opcional) y a YouTube (público, 16:9, `#1 · …`, 2 líneas de resumen arriba). Pasar el video de prueba a borrar.
4. **Enviar el programa a Apple** el mismo día (Connect → Añadir programa → feed RSS de Spotify: Configuración → Disponibilidad → Distribución RSS). Aprobación: días. Pedir el número que asigna Apple y hacer el deploy.
5. **Daniel debe validar** su bio, "Juntos", el Mito y la franja (hoy son texto redactado por Claude a partir de lo dicho por Vic). Además, su nombre ya figura públicamente en el banner y en Spotify como creador.
6. **Dominio:** Vercel → Settings → Domains agregar `detrasdelcartel.com` (y `www`); Hostinger → reemplazar los registros del estacionado por los que Vercel indique. Después actualizar la dirección del banner y las bios.
7. **Logo simple** (Stitch: cartel + micrófono, sin texto, transparente) para menú, favicon y marca de agua de YouTube (150×150). Hoy el menú usa `MiniMark.jsx` (dibujo provisorio de Claude). **Foto de perfil** 800×800 y **bio de Instagram** (opciones armadas, 150 caracteres).
8. **Vista previa al compartir el link** (Open Graph: título, descripción e imagen del emblema).
9. **Rotular la duración** ("Duración 0:11") para que no se confunda con una hora (Vic la leyó como hora el 21-09).
10. **Al lanzar en serio:** quitar `noindex` (3 capas: meta en `index.html`, `public/robots.txt`, header `X-Robots-Tag` en `vercel.json`), hacer pública la cuenta de Instagram, repetir `/security-review`, revisar promesas públicas.
11. **Backup:** decisión de Vic (¿entra al script diario de `_scripts/backup_inmovalue.sh` o va aparte?). Hoy: la Mac (Time Machine) + el repo privado de GitHub (al día tras el deploy del 22-09).
12. Opcionales: botón QR en la barra de dispositivos (implica abrir el servidor dev a la red local); Google Forms en lugar del `mailto:` para "Proponé un tema"; ¿Spotify for Creators envía video HLS a Apple? (verificar); subir Vite (cambio mayor; solo afecta al servidor de desarrollo).

## 📜 HISTORIAL RESUMIDO
- **18-09:** la app llega generada por otra herramienta (prototipo React). Auditoría de seguridad; git, docs, cuentas separadas; SSH dedicada; panel 8002.
- **19-09:** publicada en modo "en construcción" (logo + barra roja) con `noindex` y headers de seguridad; modo día/noche.
- **20-09:** fotos y bios reales de los conductores; recuadro "Juntos"; "lado B"; menú y hero nuevos; logos (emblema cobrizo), banner de YouTube y portadas; estructura definitiva de la landing.
- **21-09:** landing completa publicada; conexión con YouTube (feed roto → API oficial con clave en Vercel); 3 `/security-review` sin hallazgos; Spotify y Apple creados sin publicar episodios; documentación al máximo detalle.
- **22-09 (01:14):** deploy de crema + fix de la API + enlace de Spotify (`e8aacba`), verificado en vivo; 4.ª `/security-review` sin hallazgos.
- **22-09 (~01:25):** pie de página corregido a pedido de Vic: "Daniel Bryn" y "Víctor Miascovsky" no se cortan entre renglones (`whitespace-nowrap`) y el mail queda en UNA línea (columnas apiladas en celular, `flex flex-col sm:flex-row`); medido en 8 anchos (320-1440 px): mail en una línea, sin desborde. 5.ª `/security-review` sin hallazgos.

## 🚦 CÓMO RETOMAR EN OTRA SESIÓN
1. Leer este HANDOVER, `PLATAFORMAS.md` y `RUNBOOK.md`. Abrir el chat en `PROYECTOS_APPS/detras-del-cartel`.
2. `git status -sb` y `git log --oneline origin/main..HEAD` (debería estar todo subido; si aparecen commits, son cambios sin publicar).
3. Verificar en vivo: `curl -s https://detras-del-cartel.vercel.app/api/episodios`.
4. Mostrar cualquier cambio primero en `localhost:5173`; publicar solo con OK de Vic y `/security-review`.

## Dónde manejar cada cosa
| Tema | Dónde |
|---|---|
| Esta web (código, textos, deploy, YouTube, Spotify, Apple) | Chat abierto en `detras-del-cartel` |
| Panel de apps (8002) y neurona | `inmovalue-brain-app` |
| Ecosistema Inmovalue (CRM, webpage, etc.) | Sus propios chats. Esta app no interviene. |


---

## 🌐 Acceso remoto desde la MacBook Air y el celular (2026-10-06)

Esta app se abre desde el **menú del ecosistema** (brain-app, puerto 8002), que es el
punto de entrada único al ecosistema desde afuera:

    http://macbook-pro-de-victor.tail460b3a.ts.net:8002     → botón "▶ Abrir" de esta app
    (también responde el nombre corto: http://macbook-pro-de-victor:8002)

El menú la levanta si está apagada, espera a que el puerto conteste y redirige solo. La
app queda en el puerto **5173**, con el mismo host por el que se entró al menú.

### 🔴 Su `start.command` cambió: ya no abre el navegador cuando lo lanza el menú

El script terminaba con `open http://localhost:<puerto>`, y ese `open` corre **en la Mac
que ejecuta la app**. Al abrirla desde la MacBook Air, la pestaña se abría en la Air (bien)
y además una de más en el Mac Pro, que no servía a nadie y se acumulaba.

Ahora ese `open` está dentro de `if [ -z "$BRAIN_LAUNCH" ]`:

| Cómo se lanza | ¿Abre navegador en esta Mac? |
|---|---|
| Desde el menú del 8002 (pasa `BRAIN_LAUNCH=1`) | **No** — la pestaña se abre donde se apretó |
| Doble clic desde Finder | **Sí**, igual que siempre |

**No borrar ni "simplificar" esa condición.** Si se saca, vuelven las pestañas sueltas.

### Cómo la levanta el menú

- Ejecuta este `start.command` con `zsh -lc`, **no con `open`**: así no se abre ninguna
  ventana de Terminal. Lo que antes se veía en esa ventana va a
  `inmovalue-brain-app/.logs/<app>.log`.
- **Si la app ya responde en su puerto, el menú NO ejecuta el script.** Importa porque
  este `start.command` hace `kill -9` del proceso del puerto y lo relanza: sin ese
  chequeo, apretar "Abrir" sobre una app que estaba funcionando la tiraba abajo.
- Le pasa un **entorno limpio** (HOME, USER, LOGNAME, PATH, SHELL, LANG, TMPDIR,
  NODE_ENV, BRAIN_LAUNCH), no el del menú. Heredar el entorno del menú rompía la
  configuración de las apps: Next no sobrescribe una variable que ya viene del entorno.
- El puerto sale de `inmovalue-brain-app/neuronas/apps/<app>.md` (campo `puerto:`) y la
  app tiene que estar en el `COMMAND_MAP` de `api/launch/route.ts`. Sin lo primero no hay
  link; sin lo segundo, "Abrir" responde *App desconocida*.

### Esta app escucha solo en 127.0.0.1 → va por Tailscale Serve

No está abierta a la red: se publica dentro del tailnet con

    tailscale serve --bg --http=5173 http://127.0.0.1:5173

Ya está configurado y persiste entre reinicios. **Serve responde al NOMBRE del tailnet,
no a la IP `100.x`**: por IP devuelve `404 page not found` (lo contesta Tailscale, no la
app, y parece un error de la app). El menú traduce la IP al nombre solo, así que
entrando por el menú da igual.

### Se puede bajar desde el menú

El botón **⏹** de su tarjeta la detiene: busca quién escucha su puerto con
`lsof -ti:<puerto>` y le manda SIGTERM. Pide confirmación. Hace falta porque sin
ventana de Terminal no hay otra forma de pararla.

### 🔴 Vite BLOQUEA los hosts que no conoce (Next solo avisa)

Entrar por Tailscale devolvía `Blocked request. This host (...) is not allowed` en lugar
del sitio: es la defensa de Vite contra DNS rebinding. **Esta era la única app del
ecosistema que fallaba al abrirse desde el menú.** Resuelto con `server.allowedHosts`
en `vite.config.js` — solo afecta al servidor de desarrollo, **no al build ni a Vercel**.

Si cambia el nombre del tailnet, actualizar esa lista. Toda app nueva con Vite necesita
lo mismo.

### Qué NO cambió

- La app, su código y sus datos: intactos.
- El doble clic del `start.command` desde Finder: igual que siempre.
- **Las pestañas son independientes, los datos no.** Lo que se hace desde la Air queda
  guardado en el Mac que corre la app y se ve desde el Pro al recargar; lo único que no
  se comparte es la ventana del navegador.

Detalle completo y las trampas de la sesión: `inmovalue-brain-app/_Info Proyecto/HANDOVER.md`.
