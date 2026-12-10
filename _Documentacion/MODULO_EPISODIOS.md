# MÓDULO EPISODIOS — de la grabación a las plataformas

> Creado el **2026-12-10**. Es el manual de cómo se publica un episodio del podcast.
> 🔴 **Este documento existe porque el conocimiento no puede vivir en un chat.** Todo lo que se
> aprenda sobre publicar episodios se escribe acá en el momento, no al final.

---

## 1. Lo que hay que entender antes que nada

**No se publica en tres lados. Se publica en DOS.**

```
  Episodio editado (.mp4)
   │
   ├─► YOUTUBE ─────────────────► se sube el VIDEO. Fin.
   │
   └─► SPOTIFY FOR CREATORS ────► se sube el AUDIO (o el video)
          │                       (es el HOSTING: ahí vive el podcast)
          └─► genera el FEED RSS
                 ├─► Apple Podcasts   ─┐
                 ├─► Amazon Music      │  se conectan UNA sola vez
                 ├─► iVoox, Pocket…    │  y después reciben cada
                 └─► cualquier otra   ─┘  episodio nuevo SOLAS
```

🔴 **A Apple Podcasts no se le sube nada, nunca.** Lee el RSS que nace en Spotify for Creators.
Se conecta una vez (está en `RUNBOOK.md` → "Día de lanzamiento") y no se toca más. Lo mismo vale
para cualquier plataforma que se agregue después: se le da el feed y listo.

**YouTube y el podcast no se alimentan entre sí.** YouTube no manda nada a Spotify ni al revés.

---

## 2. Dónde está cada cosa

| Qué | Dónde |
|---|---|
| Episodios editados (.mp4) | `~/Library/Mobile Documents/com~apple~CloudDocs/Personales/Detras del cartel/Episodios/` |
| Escaletas de rodaje | `…/Detras del cartel/Grabacion/Escaleta final 16-10.xlsx` (una hoja por capítulo) |
| Material derivado de cada episodio | `…/Episodios/_material/<CAPÍTULO>/` |

🔴 **Los videos NO se copian al repositorio ni al disco del Estudio.** Pesan ~2,5 GB cada uno, ya
están respaldados por iCloud y duplicarlos solo desordena. Las herramientas los leen donde están.
En el repositorio vive solo el código.

### Estado al cerrar el 10-12-2026

| Episodio | Tema eje | Duración | Transcripción | Publicado |
|---|---|---|---|---|
| CAP 01 | La decisión del precio y por qué el 95% no vende | 22:39 | ✅ corregida | ✅ YouTube · Spotify · Apple · web |
| CAP 02 | La herencia familiar: tres hermanos y una casa | 19:27 | ✅ corregida | ⏳ falta miniatura, título y textos |
| CAP 03 | Vender para comprar: la operación simultánea | 24:03 | ✅ corregida | ⏳ falta título y textos |

**Sale uno cada 15 días** (Vic, 10-12). El 01 salió el 10-12 → el 02 va cerca del 25-12.

Los tres: 1920×1080, 60 fps, audio AAC estéreo 44 kHz, **sin subtítulos embebidos**.

---

## 3. Las escaletas: qué sirve y qué no

Cada capítulo tiene su escaleta con los bloques y los tiempos **planificados**. La estructura se
repite en los tres, y eso es bueno: los capítulos de YouTube van a tener la misma forma siempre y
el oyente la reconoce.

```
  Arranque (hook) → Caso eje → Buzón caso 1 → Buzón caso 2 → Mitos → Cierre
```

🔴 **Los tiempos de la escaleta NO son los del video.** La escaleta del CAP 01 planifica hasta
20:30 y el capítulo dura 22:39: todo se corrió. Para los capítulos de YouTube hace falta cruzar:

```
  escaleta       →  QUÉ bloques hay y cómo se llaman
  transcripción  →  EN QUÉ MINUTO arranca cada uno de verdad
  ───────────────────────────────────────────────────────
  resultado      →  08:42 Por qué el precio alto espanta
```

🔴 **Los datos que se publican salen del VIDEO, no de la escaleta** (Vic, 10-12): si en el hook
dice un porcentaje distinto al que estaba planificado, vale el que dijo. Se verifica contra la
transcripción antes de escribir cualquier descripción.

---

## 4. Herramientas

### Transcribir (local, 0 tokens)
```
python3 tools/transcribir-episodio.py "<ruta del .mp4>"
python3 tools/transcribir-episodio.py --todos
```
Deja en `_material/<CAPÍTULO>/`:
- `transcripcion.txt` — cada tramo con su minuto. **Es lo que se cruza con la escaleta.**
- `subtitulos.srt` — la pista para subir a YouTube.
- `texto.txt` — el texto corrido.

Corre con el Python del Estudio (`inmovalue-estudio-app/.venv/bin/python`), que tiene
`mlx-whisper`. **Por qué no se usa `motor/dictar.py` del Estudio:** ese está hecho para audios
cortos y solo devuelve texto, sin tiempos — inservible para capítulos.

🔴 El `VOCABULARIO` del script (nombres de los conductores, barrios, términos inmobiliarios) es lo
que evita que salga "Miascovsky" mal escrito. **Es la razón por la que no alcanza con los
subtítulos automáticos de YouTube**, que cometen justamente ese error.

### Subir a YouTube
Hoy existe `inmovalue-contenido-app/scripts/reporte-video/publicar_youtube.py`, que anda por
**Chrome ya logueado** (perfil `~/.chrome_youtube`, puerto 9224) y **no usa claves**.
🔴 Está clavado en el canal de Inmovalue: **aborta si el canal no es ese**. Para el podcast hay
que parametrizarlo y usar un perfil de Chrome aparte, logueado con el Gmail del podcast.
Eso **no cruza credenciales**: son sesiones de navegador distintas, no claves compartidas.

### Miniaturas
`tools/miniatura-episodio.py` — **el procedimiento completo está en el §10**, «CÓMO SE HACE UNA
MINIATURA». En dos líneas: el **diseño con el texto lo hace Google Stitch**, y el programa
**recorta a los conductores e incrusta** sus figuras sobre ese diseño, en **1280×720**, con el
emblema arriba a la derecha. Todas comparten plantilla para que se reconozcan como serie.

---

## 5. Subtítulos: pista, no quemados

| | |
|---|---|
| **Quemados** (pegados en la imagen) | ❌ No, para un podcast 16:9. Son para redes verticales que se ven sin sonido; acá tapan la cara del que habla y no se pueden apagar |
| **Como pista** (`.srt` que se sube aparte) | ✅ Sí. El espectador los prende o apaga, ayudan a que YouTube entienda de qué habla el video, y escriben bien los nombres propios |

Cruza con lo que Vic pidió el 07-10 para la receta de edición del Estudio (*"para contenido largo
solamente los cortes, las transiciones con sonidos, el subtitulado"*): para 16:9 eso se cumple con
pista. **Decisión pendiente de Vic** si lo quiere quemado igual.

---

## 6. Qué lleva cada plataforma

Se escribe **una vez** el contenido (de qué trata el episodio, sus secciones) y se adapta a dos.

| | YouTube | Spotify (y de ahí todas las demás) |
|---|---|---|
| Descripción | Con los capítulos como `00:00 Nombre` — **eso crea los hipervínculos** | Sin esos tiempos: ahí no funcionan igual. Acepta HTML básico (`h1`, `h2`, listas, `p`, `br`) y enlaces `https` |
| Imagen | Miniatura **1280×720** | Portada **cuadrada** del episodio (o hereda la del programa) |
| Otros | Etiquetas, idioma, "no es para niños", lista de reproducción | Número de episodio y temporada |

### Lo que dice la documentación oficial (verificado el 10-12-2026)

**Apple** — [cómo funciona su búsqueda](https://podcasters.apple.com/support/3686-search-on-apple-podcasts):
pesa los metadatos (nombre del programa, del canal, título del episodio), la popularidad
(seguidores y reproducciones) y el comportamiento de quien busca. **Las reseñas y valoraciones NO
entran en la búsqueda.** Recomienda títulos específicos y únicos, y **evitar emojis**.
No publica pesos ni fórmula: no se puede prometer un resultado.
· [Requisitos del feed](https://podcasters.apple.com/support/823-podcast-requirements): RSS 2.0,
feed público, GUID que **nunca** cambia, `pubDate` en formato RFC 2822.
· [Categorías](https://podcasters.apple.com/support/1691-apple-podcasts-categories): una primaria y
una secundaria. **La primaria decide la página de categoría, los rankings y las recomendaciones.**
En Business hay Investing, Entrepreneurship, Marketing y Management.
· ⚠️ [Calendario de fin de año](https://podcasters.apple.com/5628-holiday-delivery-schedule-2026)
(14-10-2026): hay demoras del **24-12-2026 al 1-1-2027** para canales y suscripciones nuevos.
Los **programas nuevos y los episodios no se ven afectados**, pero conviene no dejar el envío a
Apple para esos días.

**Spotify** — [por qué un programa nuevo no aparece](https://support.spotify.com/us/creators/article/show-not-appearing-in-search-results/):
tarda horas en entrar a la búsqueda, y los programas nuevos quedan abajo mientras construyen
audiencia. · [Rankings](https://support.spotify.com/us/creators/article/podcast-charts-on-spotify/):
se basan en **audiencia única semanal** y en crecimiento; la lista en la que entra sale de la
**primera categoría del RSS**. · [Categorías](https://support.spotify.com/us/creators/article/changing-podcast-show-categories-on-spotify/):
salen de `<itunes:categories>`. · [Notas del episodio](https://support.spotify.com/us/creators/article/formatting-your-show-notes/):
ese HTML **se manda tal cual a todas las plataformas**.

**YouTube** — [distribuir podcasts](https://support.google.com/youtube/answer/13175969?hl=es):
un podcast en YouTube **es una lista de reproducción** y cada episodio un video. Marcarla como
podcast da: presencia en **YouTube Music** (con descarga y reproducción en segundo plano **sin
Premium**), la insignia de podcast, la sección `youtube.com/podcasts`, y mejor búsqueda y
recomendación. **Los Shorts no entran en YouTube Music.**
· [Insights](https://support.google.com/youtube/answer/9002587): la pestaña "Reach" muestra cómo
te descubren (impresiones y CTR). Es el número para saber si el video se está recomendando.

🔴 **Pendiente de verificar:** los artículos de YouTube sobre metadatos (título, descripción,
capítulos, etiquetas, subtítulos) y todo lo de **AEO/GEO** (que ChatGPT, Gemini y Perplexity te
citen). Ver sección 8.

---

## 7. 🔴 CÓMO SE PUBLICA UN EPISODIO — procedimiento completo

Probado de punta a punta con el CAP 01 el 10-12-2026. **Seguir en este orden.** Lo que figura
como «la app» es la pantalla 🎬 Episodios de `localhost:5173` (barra flotante, botón claqueta).

### Antes de empezar, una sola vez en la vida
- **Autorizar YouTube:** `python3 tools/youtube-auth.py` con la cuenta del podcast. Ya hecho.
- **Canal verificado por teléfono** en `youtube.com/verify`. Sin eso YouTube rechaza las
  miniaturas propias con un 403. Ya hecho.
- **La lista del programa marcada como podcast:** Studio → Contenido → Playlists → «Detrás del
  Cartel» → Configurar como podcast. Es lo único del circuito que NO sale por API. Ya hecho.
  🔴 Por API devuelve `failedPrecondition`: **la lista necesita una imagen CUADRADA** (está en
  la referencia de errores, no en la guía). La que YouTube hereda del primer video es 16:9 y
  por eso nunca alcanza. Verificado: con la portada cuadrada cargada, `podcastStatus: enabled`.
- **El alta en Apple por RSS** (Paso 6). Hecha el 10-12: `id6845735157`.

### Paso 1 — El material (todo en la app)
| Botón | Qué hace | Hace falta antes |
|---|---|---|
| **Transcribir** | mlx-whisper local → `transcripcion.txt`, `subtitulos.srt` y `subtitulos.vtt` | el .mp4 en `Episodios/` |
| **Fotogramas** | saca los cuadros candidatos del video | — |
| **1 · Fondo** | el fondo con el dato y la frase, por código | el dato y la frase |
| **2 · Miniatura** | 1280×720 para YouTube + hoja de control | el fondo y los fotogramas |
| **Portada cuadrada** | 3000×3000 para Spotify y Apple | lo mismo |
| **3 · Probar en todas** | la miniatura en los 8 lugares reales | la miniatura |
| **Borrador de publicación** | título, descripción y capítulos cruzando escaleta y transcripción | la transcripción |

🔴 **Los fotogramas son por episodio.** Las caras del CAP 01 no sirven para el CAP 04: cambia
la ropa, la luz y la posición.

### Paso 2 — Revisar los textos (esto es lo que más tiempo lleva)
En `_material/<CAPÍTULO>/ajustes.json`. **Lo que se escribe ahí manda sobre la escaleta**, que
es lo planificado y no siempre es lo que se dijo:

```json
{
  "titulo":    "El 95% no se vende: la decisión del precio | Detrás del Cartel #1",
  "resumen":   "Las dos o tres líneas de arriba. Es lo primero que se lee.",
  "capitulos": { "Buzón: Caso 1": "Consulta: exclusiva por 4 meses, dos visitas" },
  "minutos":   { "Caso Eje: Precio": "03:19" },
  "respuestas": { "<la pregunta textual>": "Lo que efectivamente contestaron" }
}
```

**Las tres reglas que costaron caro:**
1. **MANDA EL AUDIO, no la escaleta.** La escaleta del CAP 01 decía 96 % y en el video se dice
   95 %; decía «salir 15 % arriba» y dicen 10 %; nunca dicen «90 días». Todo nombre o número
   se cruza contra `transcripcion.txt` antes de publicarlo.
2. **Los minutos marcados «regla de tres» son aproximados.** Verificarlos a mano y escribirlos
   en `minutos`. Un capítulo 30 segundos corrido manda al que hace clic a otra cosa.
3. **Nada a medio escribir sale.** `subir-episodio.py` FRENA si encuentra «[BORRADOR», texto
   entre paréntesis sin completar o «PENDIENTE». No es opcional ni se puede saltear.

Después de editar `ajustes.json`, volver a apretar **Borrador de publicación**.

### Paso 3 — YouTube (automático)
Botón **«Subir a YouTube (privado)»**. Sube el video en pedazos de 8 MB, le pone la miniatura,
carga el `.vtt` (subtítulos ARRIBA del cuadro, fuera de los rótulos con los nombres) y lo mete
en la lista del programa.

- Queda **privado**. Mirarlo: miniatura, capítulos, calidad.
- ⏳ **El 1080p tarda.** Al principio sólo ofrece 360p: es el procesamiento de YouTube, no un
  problema de la subida. `python3 tools/estado-episodio.py --episodio "…"` lo dice sin adivinar.
  🔴 No borrar el video por esto (pasó el 10-12: se borró un archivo de 2,4 GB al pedo).
- Corregir textos sin resubir: `--solo-textos`. Rehacer lo que falló: `--completar`.
- Hacerlo público: `--visibilidad public`. Con fecha: `--programar "2026-12-24 09:00"`
  (hora de Buenos Aires; el programa la convierte).

### Paso 4 — Spotify (a mano, no hay API)
En la app, pestaña **Spotify**: están el título, la descripción y los pasos con sus enlaces.

🔴 **Apagar la traducción de Chrome.** Rompe el botón «Siguiente» con un «Algo salió mal» que
no explica nada.

1. `creators.spotify.com` → Continuar con Google → **Nuevo episodio**
2. **Subir el MP4, NO el audio.** La documentación de Spotify: el video se entrega como video
   EN Spotify y como **audio por RSS** en todas las demás plataformas. Subiendo el video se
   tienen las dos cosas. (Al principio se subió el MP3 por precaución; era innecesario.)
3. **Título sin la marca ni el número**: «El 95 % no se vende: la decisión del precio». El
   programa ya es la carpeta y el número va en su campo.
4. **Descripción CON los minutos.** Spotify avisa «Timestamps detected» y los usa como
   capítulos. (Estaba documentado al revés; corregido el 10-12.)
5. **DOS imágenes, no una:**
   · **Portada del episodio**, cuadrada → `PORTADA_CAPNN.jpg`. Es la que viaja por el RSS a
     Apple y al resto. La importante.
   · **Miniatura** 16:9 → `MINIATURA_CAPNN.jpg`, la misma de YouTube a propósito.
6. **Temporada `1`, Episodio `N`**, enteros sin cero adelante (lo pide Apple para sus analíticas).
7. Explícito **No** · Promocional **No** (eso es para publicidad paga, no para nombrar la web).
8. Capítulos automáticos **apagados** (los nuestros están verificados), comentarios **sí**.
9. Publicar. **Transcripción automática: se prende DESPUÉS**, recién ahí se destraba.

### Paso 5 — La web
Se actualiza sola: lee el canal de YouTube cada pocos minutos y muestra los episodios públicos.
No hay que tocar nada **salvo** que cambie un enlace de plataforma (`src/App.jsx`,
`siteConfig.channels`).

### Paso 6 — Apple, una sola vez en la vida ✅ HECHO el 10-12-2026
**Ya está: `podcasts.apple.com/podcast/id6845735157`.** Queda escrito por si alguna vez hay que
rehacerlo o dar de alta otro programa.

Con el primer episodio publicado en Spotify nace el feed RSS: **Configuración → Disponibilidad
→ Distribución RSS** (`anchor.fm/s/…/podcast/rss`). Ese enlace se pega en Apple Podcasts
Connect → Añadir programa → con un feed RSS. Se aprobó **el mismo día**, no los «varios días»
que dice la documentación. ⚠️ Del 24-12 al 1-1 Apple demora las **altas nuevas**; un episodio
de un programa ya aprobado entra igual.

Lo que pide el panel y no estaba en la investigación:
- **Una sola categoría** (quedó **Business**), aunque la documentación hable de hasta tres.
  Define con quién te compara y a quién te recomienda: no es un trámite.
- **«Este programa no incluye contenido de terceros»**: marcado. El jingle y la música son
  propios o de biblioteca.
- **No hay banner.** El fondo oscuro lo genera Apple con los colores de la portada cuadrada.
  No existe campo ni archivo. Lo único que se controla es la portada.
- Se da de alta con el **Apple ID del podcast**, no con el personal.

Después del alta, por unos días: el buscador de Apple no lo encuentra y la ficha dice
«Episodios: 0». Es indexación, no un error. **No se toca nada.**

🔴 **El audio lo genera Spotify.** Verificado sobre el feed real: entrega `audio/mpeg` de
21,7 MB aunque lo que se subió fue el MP4. No hay que subir un MP3 a ningún lado.

**El botón de la web** (`src/App.jsx`, `siteConfig.channels`) va con la URL **sin país**:
`https://podcasts.apple.com/podcast/id6845735157`. Apple redirige a cada visitante a su tienda;
con `/ar/` o `/us/` fijo, el de afuera ve una tienda que no es la suya.

---

## 8. Pendientes

- [x] **Transcritos los tres capítulos** (10-12, desde la pantalla nueva). CAP 02: 19:26 · CAP 03: 24:02.
- [x] **Capítulos y descripciones de los tres**: `tools/publicacion-episodio.py` cruza escaleta y
      transcripción (§9). Los `publicacion.json` están en `_material/<CAPÍTULO>/`.
      **Falta redactarlos**: los nombres son de producción («Buzón: Caso 1»).
- [x] **Porcentaje del hook del CAP 01, verificado contra la transcripción.** 🔴 **El video se
      contradice a sí mismo**: en [00:02] dice *"Solo se vende cada mes el 4% de las propiedades
      en la Ciudad de Buenos Aires. El 95% restante no se va a vender este mes"*. Si se vende el
      4%, el resto es el 96%, no el 95%. La escaleta dice 4% / 96%; al grabar salió 4% / 95%.
      **Lo detectó Vic el 10-12.** Como el video no se vuelve a editar, la miniatura dice **95%**,
      que es lo que se escucha. Si alguna vez se rehace el hook, va 96%.
- [x] **Autorizada la cuenta del podcast en YouTube con permiso de subida** (10-12). El botón
      sube por API; ya no se abre Studio. Google Cloud propio del podcast, app en producción.
      Queda sin efecto lo del perfil de Chrome y el robot de navegador: no se usa ninguno.
- [x] **Alta en Apple Podcasts** (10-12, aprobada el mismo día): `id6845735157`. §7 Paso 6.
- [x] **Lista de YouTube marcada como podcast** (10-12): pedía imagen cuadrada.
- [ ] 🎵 **Jingle con licencia para el CAP 04** (cerca del 24-01). El bumper actual se generó
      con Suno en cuenta **gratuita** (se capturó la reproducción; el MP3 es una conversión con
      ffmpeg, sin metadatos de Suno) y suscribirse después no da derechos hacia atrás.
      **Vic decidió el 10-12 que los CAP 01-03 quedan como están y se cambia del 04.** Camino:
      un mes de Suno Pro regenerando y bajando el archivo, o biblioteca comercial. Guardar el
      comprobante y la fecha.
- [x] **Miniatura del CAP 01** — hecha el 10-12 (`Miniaturas/MINIATURA_CAP01.jpg`), **a la espera
      del OK de Vic**. Procedimiento y herramienta cerrados (§10).
- [x] **Miniatura del CAP 03**: `70%` / «vende para comprar» — el dato está dicho textual en
      [00:00] de la transcripción. Pasó la batería.
- [ ] **Miniatura del CAP 02: elegir entre dos opciones** (en `_trabajo/CAP02/`, las dos ya
      armadas y probadas). El capítulo **no tiene ningún número de titular**, así que:
      **A)** `2 AÑOS` / «y nadie habla» — de [00:20]: *"la casa pasa en dos años y se viene
      cayendo a pedazos"*. **B)** `NADIE` / «quiere decirlo primero» — de [00:00]: *"nadie quiere
      ser el primero en decir, tenemos que vender la casa de los viejos"*. **Decide Vic.**
- [ ] **Subir 2 o 3 versiones de cada una y dejar que YouTube las pruebe en A/B.**
- [ ] 🔴 **Decidir el título del CAP 01.** El borrador toma el «Tema Eje» de la escaleta, que
      dice **96%**; el video dice **95%** y la miniatura también. Hay que elegir uno y que el
      título, la miniatura y lo que se escucha digan lo mismo. **Decide Vic.**
- [ ] **Investigación SEO/AEO/GEO** (pedida por Vic el 10-12): qué conviene generar para que el
      podcast sea encontrable y citado por buscadores con IA. 15 fuentes oficiales ya verificadas
      (las de la sección 6); **falta todo lo de AEO/GEO**, que no se pudo verificar.
- [ ] Decidir si los subtítulos van también quemados.
- [x] **El menú dentro de la app** — construido y probado el 10-12 (§9).
- [x] **El título del CAP 01 quedó decidido** (Vic, 10-12): «El 95% no se vende: la decisión
      del precio | Detrás del Cartel #1». El gancho adelante y el número al final, porque en el
      celular YouTube corta cerca de los 40 caracteres. Dice 95 %, igual que el audio.
- [ ] **Páginas por episodio** (`/ep/N`): habilitarían los botones de compartir con imagen y
      texto propios y el SEO por capítulo. Hoy se comparte la home. Sin decidir.
- [ ] **LinkedIn como cuarta plataforma** en `tools/plataformas.py`. Es agregar una entrada.
- [ ] **Transcripciones de Spotify**: los interruptores estaban en gris al publicar. Volver a
      mirarlos con el episodio ya procesado.

---

## 9. El menú de la app — CONSTRUIDO el 10-12-2026

Pedido de Vic (10-12): *"cómo vamos a automatizar esto adentro de la aplicación… porque mañana se
cierra este chat y pierdo todo el conocimiento"*.

**Dónde está:** barra flotante de `localhost:5173` → botón de la claqueta 🎬.
`src/dev/Episodios.jsx` + `app/api/episodios-local/[accion]/route.js`.
Va **solo en desarrollo**, con los mismos candados que el botón de publicar (404 en producción,
token en memoria, sólo nombres de casa, y 🔴 **lista blanca de programas**: del navegador sólo
viaja QUÉ episodio y QUÉ acción, nunca un comando).

**🔴 Sin tope de cantidad** (Vic, 10-12: *"no definí una cantidad, así que debería ser
ilimitada"*): se lee la carpeta de iCloud; si mañana hay 40 capítulos, salen 40.

### Qué muestra y qué hace
Por cada capítulo: peso, duración real, y cinco semáforos — transcripción · subtítulos ·
miniatura · probada · publicación — más si ya está en el canal (cruza el feed de YouTube).

| Botón | Qué corre | Qué deja | Cuánto tarda |
|---|---|---|---|
| **Transcribir** | `tools/transcribir-episodio.py` (mlx-whisper local) | `transcripcion.txt` + `subtitulos.srt` | minutos; la pantalla muestra el avance |
| **1 · Fondo** (con el dato y la frase) | `tools/fondo-miniatura.py` | `_fuentes/FONDO_EPNN.png` | instantáneo |
| **2 · Miniatura** | `tools/miniatura-episodio.py` | **dos archivos**: `MINIATURA_CAPNN.jpg` (la que se sube) y `…_VISTA.jpg` (hoja de control: la misma grande y, abajo, al tamaño real de 360 px) | ~20 s (recorta a los dos con RVM) |
| **3 · Probar en todas** | `tools/prueba-miniatura.py` | `…_PRUEBA.jpg`: la miniatura metida en los 8 lugares donde se ve | instantáneo |
| **Borrador de publicación** | `tools/publicacion-episodio.py` | `publicacion.json` | instantáneo |
| **Subir a YouTube** | abre YouTube Studio | — | a mano |

### 🔴 CÓMO SE SUBE A YOUTUBE (circuito cerrado el 10-12-2026)

Todo por la **API oficial**, desde la app. Nada de Studio y nada de robots de navegador: un
robot que mueve el mouse se rompe el día que Google cambia un botón.

`tools/subir-episodio.py` hace, en este orden: sube el video en pedazos de 8 MB (reanudable),
le pone la miniatura, carga el `.srt` y lo mete en la lista del programa. **Siempre en
privado**; la fecha se pone aparte.

| Opción | Para qué |
|---|---|
| (sin opciones) | Sube el episodio entero |
| `--completar` | Rehace sólo lo que falló, sobre el video ya subido |
| `--solo-textos` | Corrige título, descripción y capítulos sin resubir el archivo |
| `--visibilidad public\|private\|unlisted` | Cambia la visibilidad |
| `--programar "AAAA-MM-DD HH:MM"` | Fecha de estreno |

**Lecciones de la primera subida real, todas convertidas en código:**
- Un paso secundario que falla **no corta** la subida: el id del video se guarda apenas
  termina el archivo. Si no, el próximo clic sube 2,4 GB duplicados.
- **Las miniaturas propias piden el canal verificado por teléfono** (`youtube.com/verify`).
  Hasta que no lo esté, YouTube las rechaza con un 403.
- La pista de subtítulos se **reemplaza**, y sólo la propia: la automática de YouTube
  (`trackKind: asr`) no se puede tocar y devuelve un 403 que parece de permisos y no lo es.
- **El video no se agrega dos veces a la lista.** Cada `--completar` lo volvía a meter: quedó
  seis veces.
- Nada con marcas de borrador o texto de relleno puede subir: hay un control bloqueante.

### 🔴 LOS SUBTÍTULOS VAN ARRIBA DEL CUADRO (probado el 10-12-2026)

Abajo es donde la edición dibuja los rótulos con los nombres de los conductores, y los
subtítulos se los montaban encima. Vic: *«aparecen en la edición nuestros nombres y los
subtitulados de YouTube se ponen arriba»*.

**Lo que se probó, en este orden, sobre el video real:**
1. ¿Se pueden apagar desde la página? **No.** La documentación oficial de YouTube sólo permite
   forzarlos ENCENDIDOS (`cc_load_policy=1`). El `0` significa «seguí la preferencia del
   espectador», no «apagados». Es deliberado: es una preferencia de accesibilidad.
2. ¿Se puede mover la posición? **No está documentado, ni a favor ni en contra.** Así que se
   probó: se subió el mismo texto en **WebVTT** con `line:0%` y se le pidió a YouTube el
   archivo de vuelta. Lo devolvió con los 696 carteles posicionados: **no descarta la
   posición al recibirla.** Vic lo miró en el reproductor: quedan arriba.

**Cómo quedó, para siempre y sin que nadie se acuerde:** `transcribir-episodio.py` deja
`subtitulos.srt` (la fuente, se usa para todo lo demás) y `subtitulos.vtt` con la posición.
`subir-episodio.py` sube **el .vtt**; si no existe, cae al .srt y salen abajo.

⚠️ No está en la documentación de YouTube: si algún día cambian el reproductor, esto deja de
funcionar sin avisar. Mirarlo cuando se suba un episodio nuevo.

🔴 **Lo único que NO sale por API: marcar la lista como podcast.** Y ya sabemos por qué.

La referencia de errores de la API lo dice: `failedPrecondition` ocurre al habilitar
`status.podcastStatus` en **una lista que no tiene una imagen CUADRADA**. La imagen de la
lista sale de la miniatura del primer video, que es 16:9. Por eso fallaba aunque la lista
fuera pública, tuviera video y tuviera imagen: tenía imagen, pero rectangular.

**Y la API no lo puede arreglar: no existe método para subirle una imagen a una lista.** Se
hace una vez desde **Studio → Contenido → pestaña Podcasts → convertir «Detrás del Cartel»
en podcast**, y ahí YouTube pide la imagen cuadrada. Se sube la **portada del programa**
(`portada-podcast-2000x2000-margen.jpg`), la misma de Spotify y Apple: que te reconozcan
igual en los tres lados no es un detalle.

Es lo que lo mete en YouTube Music, con descarga y reproducción en segundo plano sin Premium.

### 🔴 Las tres imágenes se miran EN LA APP (10-12-2026)
Vic apretó «Miniatura», se generaron dos archivos y no vio ninguno: *«pensando que iba a
haber algo y veo que se generaron dos cosas, no sé cómo funciona, ¿tiene preview?»*. Las tres
imágenes se ven ahora en la tarjeta del capítulo, y en grande con un clic. Nada de abrir el
Finder (es la misma regla que en Estrategia: lo que hay que revisar se mira dentro de la app).

Dos cosas que hubo que resolver para que se vean, y que conviene saber antes de tocarlo:
- **Las miniaturas no están en la web**, viven en iCloud. Las sirve `GET imagen?episodio=&cual=`
  de la API local, con los mismos candados que el resto: del navegador sólo viaja **qué**
  episodio y **cuál** de las tres; el nombre del archivo se arma en el servidor.
- **El permiso viaja en una cabecera y `<img>` no manda cabeceras**, así que la imagen se trae
  por fetch y se muestra desde la memoria del navegador: una dirección `blob:`. La CSP la
  bloqueaba y la vista previa quedaba en gris. `lib/csp.js` permite `blob:` **sólo trabajando**;
  en producción la cabecera queda idéntica y hay una prueba que lo comprueba (`npm run probar`).

El semáforo **Probada** se apaga si la miniatura se rehízo después de la última prueba: antes
decía «probada» una imagen que ya no era la que se iba a subir.

Aparte, fuera de la pantalla: `tools/calco-reproductor.mjs` + `tools/calco-restar.py` rehacen
el calco del reproductor de YouTube. **Sólo hace falta si YouTube cambia el reproductor.**

Todo local, **0 tokens**. Corre con el intérprete de la caja (`.venv/bin/python`), que es el
único que tiene torch + MPS y mlx-whisper.

### 🔴 De dónde salen los capítulos (y por qué no se inventan)
`publicacion-episodio.py` cruza **dos fuentes reales**:
- Los **bloques y sus nombres**, de la ESCALETA (`Grabacion/Escaleta final 16-10.xlsx`, hoja
  «Escaleta Cap NN v2»): es el guion del rodaje.
- Los **minutos**, de la TRANSCRIPCIÓN. **La escaleta es lo planificado y siempre se corre:**
  el CAP 01 estaba pensado en 20:30 y duró 22:38. Cada bloque se ancla buscando en la
  transcripción la frase que la escaleta tiene entre comillas angulares; si no aparece, regla
  de tres sobre la duración real. El JSON guarda **cómo se ancló cada uno**, para saber de
  cuál fiarse.

Comprobado en el CAP 01: «Buzón: Caso 2» ancló en 14:34, que es exactamente donde se lee
*"Tengo mi departamento publicado hace dos meses en 120.000 dólares"*.

Es un **borrador**: los nombres son de producción («Buzón: Caso 1») y hay que redactarlos para
el oyente. **Nada se publica sin el OK de Vic.**

### Lo que falta para que el botón de YouTube suba solo
Hoy abre Studio y se carga a mano. Para que suba el programa hace falta **autorizar la cuenta
del podcast** con el permiso `youtube.upload` (hay un `youtube-auth-setup` en la caja, pero está
autorizado contra la cuenta de Inmovalue, no contra la del podcast). **Es un paso de Vic**: el
login no lo puede hacer un programa.

---

## 10. Imágenes: qué hace falta (verificado 10-12-2026)

| Imagen | Medida | Cuántas | Estado |
|---|---|---|---|
| Miniatura del video de YouTube | **1280×720** | **una por episodio** | ❌ faltan las 3 |
| Portada del podcast (cuadrada) | 3000×3000 (mín. 1400) | **una sola para todo el programa** | ✅ ya existe (el emblema) |

🔴 **La cuadrada NO es por episodio.** La misma portada sirve para Apple, Spotify y para marcar la
lista de YouTube como podcast. Spotify permite portada propia por episodio, pero no se usa: la
consistencia de la serie vale más que la variedad.

### Criterio para una miniatura que invite a abrir (propuesto, sin aprobar)
1. **Se ve del tamaño de una estampilla.** En el celular mide ~2 cm: lo que no se lee ahí, no existe.
2. **Tres palabras, máximo cuatro.** No el título: **la tensión** (`96% NO VENDE`, no "La decisión del precio").
3. **Caras con expresión.** 🔴 **Decisión de Vic (10-12): van los DOS o ninguno** — nunca uno solo,
   menos en el lanzamiento. Los retratos de la web no sirven: son institucionales, hace falta expresión.
4. **Que las tres se reconozcan como serie**: mismo lugar del logo, misma tipografía, misma franja.
5. **Heredan el lenguaje ya construido**: cobrizo, fondo oscuro, cartel de madera. No inventar estilo nuevo.

**Sin definir todavía** (Vic, 10-12: *"primero que las herramientas funcionen y después discutamos
qué ponemos en cada uno"*): qué dice y qué muestra cada miniatura.

### Herramienta
**`nano_banana.py`, en la caja de herramientas** (`herramientas/imagenes/`), disponible para todo
el ecosistema. Acepta **fotos de referencia**: compone con las caras reales en vez de inventar
personas, que es justo lo que hace falta acá.

```
python3 herramientas/imagenes/nano_banana.py --prompt "…" --formato 16:9 \
        --ref foto-vic.jpg --ref foto-daniel.jpg --salida miniatura.png
```

Usa `GEMINI_API_KEY`, la que ya tenía el ecosistema: **no hizo falta pedir ningún acceso nuevo**.
La clave ya da acceso a 9 modelos de imagen; por defecto usa `gemini-3-pro-image` (Nano Banana
Pro), el de texto más legible dentro de la imagen — que es lo que falla en los modelos rápidos.

🔴 **SIN PROBAR al 10-12-2026:** los tres modelos devolvieron **HTTP 429 (sin cuota)**. La
búsqueda web con Gemini falló igual el mismo día. **Reintentar antes de darla por buena.**

### Qué herramienta usar, ya investigado (10-12-2026)
Se revisó la guía oficial de Google y el catálogo de Labs: **Nano Banana es la única de las tres
que sirve**. Stitch (`stitch.google.com`) es para diseñar **interfaces**, no imágenes; **Google
Labs no tiene ninguna herramienta de generación de imágenes**; Flow es de video.

**Cómo se escribe el prompt** está en `inmovalue-caja-herramientas/herramientas/imagenes/COMO_ESCRIBIR_EL_PROMPT.md`.
Lo que más importa para las miniaturas:
- 🔴 **El texto se decide ANTES**: la guía dice que conviene fijar la frase y después pedir la
  imagen con esa frase ya escrita, no que el modelo la invente mientras dibuja.
- 🔴 **El formato NO va en el prompt**, va en la configuración. Pedir "16:9" en el texto no hace nada.
- ⚠️ **La API no devuelve 1280×720.** En 16:9 da 1344×756 (1K) o 2752×1536 (2K): **hay que
  reescalar** a la medida de YouTube.
- Nano Banana 3 y 2.1 mantienen el parecido de **hasta 4 personas**; Pro acepta 5 imágenes de alta
  fidelidad. Para los dos conductores alcanza de sobra.
- Nada de negaciones ("sin autos" no funciona), y describir la luz y la cámara como un fotógrafo.
- Todas las imágenes salen con marca de agua **SynthID**.
- **Falta probar** cuál mantiene mejor las caras y el texto legible en chico: la guía no lo dice.

---

### 🎨 El estilo visual sale del VIDEO, no se inventa (10-12-2026)
🔴 **Hallazgo:** el episodio **ya tiene placas gráficas con un estilo propio** (ver segundos 5-13
del CAP 01). La miniatura tiene que hablar ese mismo idioma:
- **Tipografía fina y geométrica** (Helvetica Neue UltraLight / Light), NO gruesa.
- **Número grande, blanco, de trazo ligero**, con mucho aire alrededor.
- Un **acento rojo** (≈ `#E31E46`) sobre la palabra que importa — así marcan "no se va a vender".
- Texto secundario chico debajo, también fino.

❌ **Lo que NO va** (error cometido el 10-12 y corregido por Vic: *"demasiado vulgares, no es algo
que llame la atención"*): **Impact y Arial Black**, las tipografías de meme y de YouTube genérico.
Chocan de frente con el emblema cobrizo y con el tono del programa.

### 🔴 CÓMO SE HACE UNA MINIATURA (procedimiento cerrado, 10-12-2026)
**El reparto de tareas es fijo: el diseño lo hace Stitch, la composición la hace un programa.**
Yo no dibujo ni elijo tipografías (Vic, 10-12: *"vos no sabés diseñar"*).

1. **Diseño en Google Stitch** → un PNG 16:9 con **el texto ya puesto** (número grande blanco de
   trazo fino, acento rojo, "EPISODIO NN" en cobre, fondo oscuro con la textura de la cortina) y
   **el tercio derecho vacío**, reservado para las personas. Es el archivo `STITCH_SOLO_DISENO.png`.
   Para cambiar el texto se vuelve a pedir el diseño a Stitch; **no se retoca a mano**.
2. **Cuadros candidatos del episodio**:
   `python3 tools/miniatura-episodio.py --video "<ep>.mp4" --contactos "<carpeta>"`
   → 12 fotogramas + `CONTACTOS.jpg` para elegir uno de cada conductor **en primer plano**.
3. **Composición** (recorta a las personas con RobustVideoMatting y las **incrusta** sobre el
   diseño, sin ningún rectángulo de foto):
   ```
   python3 tools/miniatura-episodio.py \
       --diseno  ".../fondo_miniatura_ep01.png" \
       --figuras ".../candidatos/t0045.jpg" ".../candidatos/t0200.jpg" \
       --salida  ".../Miniaturas/MINIATURA_CAP01.jpg"
   ```
   Corre con el intérprete de la caja (`inmovalue-caja-herramientas/.venv/bin/python`), que es
   el que tiene torch + MPS. Dos repartos:
   - `--reparto costados` (**el que va**, por defecto): texto centrado, **una persona de cada
     lado** sangrando por los bordes. Es el único donde las caras pesan a 360 px.
   - `--reparto derecha`: texto a la izquierda y las personas apiladas a la derecha. Probado el
     10-12 y descartado: las dos cabezas se amontonan.

   🔴 El programa **desvanece en degradado el borde interno** de cada figura. Sin eso, el
   encuadre corta el cuerpo con una línea vertical recta y eso es exactamente lo que el ojo lee
   como «foto pegada».
4. **Control**: el programa deja también `*_VISTA.jpg`, con la miniatura grande **y al tamaño real
   de YouTube (360 px)**. Si a 360 px no se lee, no sirve. Es la única prueba que vale.

❌ **Lo que NO va, probado y rechazado por Vic el 10-12:** pegar la foto dentro de un **rectángulo**
al costado del diseño (*"me parece muy vulgar"*). La persona va **recortada**, sin marco, pisando
el fondo del diseño. Quedó en `Miniaturas/_trabajo/STITCH_COMPUESTA.jpg` como contraejemplo.

### 🔴 LA IA NUNCA DIBUJA A LAS PERSONAS (hallazgo del 10-12-2026)
Se probaron tres miniaturas generadas enteras con **Nano Banana** (v1, v2 y v3, en
`inmovalue-dashboard-app/public/`). **En las tres, las caras están regeneradas: no son ellos.**
A Daniel le cambia los anteojos, la barba y el óvalo de la cara; a Vic lo afina y le alisa la
piel. Se verificó recortando las caras y comparándolas contra los fotogramas reales
(`_trabajo/CARAS_IA_vs_REAL.jpg` y `CARAS_v3_vs_REAL.jpg`).

No se arregla con un prompt mejor: es lo que el modelo hace cuando dibuja a la persona. La misma
regla ya estaba escrita para Stitch en `INDEX.json` de la caja (*"NO acepta foto de referencia: no
dibuja la cara de Vic"*). **Vale para las dos herramientas:**

> **La IA hace el fondo y el texto. Nunca las personas. Las personas salen recortadas del video.**

⚠️ **Sin verificar:** la letra exacta de la política de YouTube sobre declarar contenido sintético
que representa personas reales de forma realista. Mirarla antes de publicar cualquier pieza con
caras generadas.

### 🔴 El emblema NO va en la miniatura (verificado el 10-12-2026)
Se midió: el emblema es un escudo redondo con tres líneas de letra chica. Dentro de una miniatura
que YouTube muestra a 360 px, queda en **33 px** y es una mancha cobriza; ni a 67 px se lee
(prueba en `_trabajo/LOGO_TAMANOS.jpg`). Además **YouTube ya muestra el avatar del canal** al lado
de cada video: ponerlo otra vez es decir dos veces lo mismo y gastar el lugar de las caras.

Lo que identifica la serie en la miniatura es la **tipografía**: `DETRÁS DEL CARTEL · EP 01` en
versalitas cobre, que sí se lee a 360 px. El emblema entero va en: **avatar del canal (800×800)**,
**carátula cuadrada de Spotify y Apple (3000×3000)** y **banner del canal**.
Por eso `miniatura-episodio.py` **no pone logo salvo que se pida** con `--emblema <ruta>`.

### Material de trabajo
`…/Detras del cartel/Miniaturas/` quedó ordenada el 10-12 (Vic: *"no sé dónde está"*):
- `MINIATURA_CAP01.jpg` + `MINIATURA_CAP01_VISTA.jpg` — la propuesta vigente del CAP 01.
- `STITCH_SOLO_DISENO.png` — el diseño de Stitch, sin personas.
- `EMBLEMA.webp` — el logo.
- `_trabajo/` — todo lo descartado: `candidatos/` (12 fotogramas en 1920×1080), `recortes_png/`
  (las personas ya recortadas), maquetas viejas y contraejemplos. **Nada de acá se muestra.**

### Herramientas que quedaron registradas en la caja (10-12-2026)
| id en `INDEX.json` | Qué hace |
|---|---|
| `recortar-foto` | Recorta a una persona de una **foto** y devuelve PNG transparente (RVM, 0 tokens) |
| `miniatura-podcast` | Todo el procedimiento de arriba, de punta a punta |

🔴 **Dos cosas aprendidas mirando el material real:**
1. Los planos donde salen **los dos juntos son muy abiertos**: las caras quedan chicas para una
   miniatura. Acercar el recorte no alcanza, porque están sentados separados y al cerrar se corta
   a uno. **Para que las caras pesen hay que componer** recortando a cada uno de su primer plano.
2. El fondo real del estudio es una **cortina gris verdosa y una mesa de madera**: no hay ningún
   cartel de madera, como se había supuesto al escribir el primer prompt.

### Qué dice YouTube y qué NO se pudo verificar
Oficial: regla de los tercios · tipografía legible · **no complicar el diseño** · para el que ya
te sigue, caras familiares; para el que no te conoce, **emoción reconocible**.

🔴 **No existen estudios de 2026 sobre miniaturas de podcast.** Se buscó en la documentación
oficial, el blog de YouTube y la prensa del rubro: **no hay evidencia**. Tampoco hay ninguna
recomendación sobre que el primer episodio lleve una miniatura distinta.

✅ **Lo que sí apareció** (blog oficial de YouTube, 7-12-2026): existen las **Dynamic Thumbnails**
y la **prueba A/B de miniaturas**: YouTube muestra varias versiones, mide cuál se toca más y manda
el tráfico a la mejor, incluso por tipo de audiencia. **Conclusión práctica: no hay que adivinar
cuál es la mejor — se suben dos o tres y YouTube las prueba con gente real.**

⚠️ **Sin verificar:** las medidas oficiales de la miniatura (peso máximo, formatos). Están en
`support.google.com/youtube/answer/72431`, que quedó sin abrir.

## 11. El reproductor de la web (duda de Vic, 10-12) — ya está resuelto

Vic: *"tengo un mini reproductor incrustado… la idea es que la gente lo vea ahí y no se vaya a
YouTube, porque abajo tengo las preguntas del público… ¿puede girar en el celular y verlo a
pantalla completa?"*

**Sí, ya funciona.** `src/Episodios.jsx` ya tiene `allowFullScreen` y
`allow="encrypted-media; picture-in-picture; fullscreen"`. Al tocar pantalla completa y girar el
teléfono, el video rota solo: es el comportamiento nativo del reproductor.

Lo que **no se puede evitar**: el botón "Ver en YouTube" dentro del reproductor. YouTube lo exige
en todos los videos incrustados y no hay forma de sacarlo. Sí está puesto `rel=0`, que limita los
videos sugeridos al final.

### 🔴 La calidad depende del TAMAÑO de la caja (10-12, medido)
Vic lo veía con poca definición dentro de la web. **No era la subida ni la compresión**: YouTube
sirve la resolución según el ancho del reproductor, y a 764 px entregaba 720p.

- Con `lg:-mx-16 xl:-mx-24` en la tarjeta del episodio, en escritorio pasó de **764 a 974 px**
  y ahí entrega 1080p.
- **En el celular no cambia nada**: sigue en ~322 px, porque esas clases son sólo de escritorio.
  Medido con Playwright/WebKit antes y después, en iPhone y en escritorio.
- Se hizo con el sitio sin tráfico, a pedido de Vic.

### Los subtítulos van APAGADOS en la web
El `iframe` lleva `cc_load_policy=0`. **No es garantía y queda dicho**: a quien tenga «mostrar
subtítulos siempre» en su cuenta de Google le van a aparecer igual, porque esa preferencia
manda sobre el parámetro. En YouTube quedan disponibles para quien los quiera prender.
