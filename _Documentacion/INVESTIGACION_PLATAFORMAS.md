> ## 🔴 LEER ESTO ANTES QUE EL RESTO (10-12-2026)
>
> Todo lo de abajo es correcto sobre **las reglas de Apple, Spotify y YouTube**. Lo que no
> comprobó es **qué de eso nos deja hacer el panel que realmente usamos**. Al publicar el
> CAP 01 chocamos cuatro veces:
>
> | Acá dice | La realidad del panel |
> |---|---|
> | En Spotify los minutos de los capítulos no sirven | Spotify avisa «Timestamps detected» y los usa |
> | Spotify usa una imagen por episodio | Usa **dos**: la portada cuadrada y la miniatura 16:9 del video |
> | Hay que elegir entre subir video o audio | Subiendo el **video** se tienen los dos: video en Spotify, audio por RSS |
> | Hasta 2 categorías con subcategoría | Spotify da **una sola** y **no manda la subcategoría al RSS** |
>
> **La lección:** investigar la plataforma no alcanza. Antes de dar algo por cierto hay que
> abrir el panel real y confirmar que se puede hacer. Lo corregido vive en
> `MODULO_EPISODIOS.md` §7, que es el procedimiento probado.

# INVESTIGACIÓN — Cómo nos encuentran en Apple, Spotify y YouTube

> **10-12-2026.** NotebookLM, cuaderno `b436aa69-a158-4ebf-80df-b6d4240d0987`, **12 fuentes
> oficiales** (Apple Podcasts for Creators, Spotify for Creators, Ayuda de YouTube), cada una
> abierta y verificada antes de cargarla.
>
> 🔴 Es información de FUENTES, no verdad revelada: ninguna plataforma publica su fórmula.
> Lo que sigue es lo que **ellas mismas dicen** que miran.
>
> **Lo que estas fuentes NO cubren** (y quedó pendiente): cómo redactar títulos y descripciones
> para el buscador de **YouTube** y de **Spotify**, y todo lo de **AEO/GEO** (que ChatGPT,
> Gemini o Perplexity nos citen).

---

Para un podcast inmobiliario nuevo alojado en **Spotify for Creators** (cuyo RSS alimenta a **Apple Podcasts**) y publicado en video en **YouTube**, las fuentes del cuaderno detallan principalmente las reglas de **Apple Podcasts** y aspectos puntuales de **Spotify**, mientras que en **YouTube** cubren la estructura de distribución y analíticas, pero no las recomendaciones de metadatos para su buscador.

---

### 1. Qué cargar en cada campo según las fuentes

#### Título del programa
* **Apple Podcasts:** Es uno de los metadatos principales que ordenan los resultados de búsqueda [1]. Debe ser **específico y único**, distintivo y evitar nombres demasiado genéricos o muy parecidos a programas ya existentes [2]. **No uses emojis** [2].
* **Aspecto técnico del RSS (Spotify for Creators → Apple):** Si el título incluye símbolos como `&`, comillas o apóstrofos, deben codificarse correctamente en XML (`&amp;`, `&quot;`, `&apos;`) y evitar entidades HTML nombradas como `&ldquo;` o `&rsquo;` [3, 4].
* **Spotify y YouTube:** Las fuentes incluidas en este cuaderno **no detallan** qué conviene poner en el título del programa para posicionar en los buscadores de Spotify ni de YouTube.

#### Descripción del programa
* **Apple Podcasts:** La fuente sobre cómo funciona la búsqueda en Apple no incluye la descripción del programa dentro de los factores de metadatos que ordenan resultados (solo menciona nombre del programa, nombre del canal y título del episodio) [1]. La documentación técnica solo exige que el XML esté bien formado y escape caracteres especiales en `<description>` [3, 4].
* **Spotify y YouTube:** Las fuentes del cuaderno **no especifican** recomendaciones de contenido ni peso en búsqueda para la descripción general del programa en ninguna de estas dos plataformas.

#### Título de cada episodio
* **Apple Podcasts:** Pesa directamente en los resultados de búsqueda como parte de los metadatos clave [1]. Debe ser **específico y único** para cada episodio [2]. **Evita títulos de episodios repetidos y emojis** [2].
* **Numeración (para analíticas de Apple):** Si incluís números de temporada o episodio en los campos correspondientes, usá enteros distintos de cero (`1`, `2`, `3`), y **no** `"01"` ni `"Season One"` [5].
* **Spotify y YouTube:** Las fuentes disponibles **no detallan** criterios específicos de redacción para el título de episodio en sus respectivos buscadores.

#### Notas del episodio (Show notes)
* **Spotify:** Es **obligatorio** agregar una descripción al crear un episodio nuevo en Spotify for Creators [6]. Podés usar texto enriquecido (negritas, cursivas, listas con viñetas o numeradas y enlaces) o HTML [7]. Si agregás enlaces, **solo se admiten enlaces `https`** (no `http`) [7]. Spotify envía ese HTML tal cual a todas las plataformas de escucha, aunque su visualización puede variar en cada app [8].
* **Apple Podcasts y YouTube:** Las fuentes del cuaderno **no indican** que las notas o descripciones de episodios tengan peso en la búsqueda de Apple ni detallan cómo redactarlas para YouTube.

#### Categorías (el punto más crítico de la configuración en Spotify for Creators)
Como tu RSS sale de Spotify for Creators hacia Apple, lo que cargues en la etiqueta `<itunes:category>` impacta en ambos lugares [9, 10], pero con reglas distintas:

* **Apple Podcasts:**
  * Podés elegir **hasta 2 categorías (principal y secundaria) más sus subcategorías** [11]. Apple recomienda llenar todos los espacios que sean relevantes para tu show porque aumenta el descubrimiento orgánico [11].
  * La **categoría principal** define tu aparición en la página de categoría, los **Top Charts** (aparecés en los charts de cada categoría y subcategoría elegida) y recomendaciones personalizadas; si agregás una subcategoría, esa es la que se muestra en la página del programa [12, 13]. La **categoría secundaria** suma visibilidad en páginas de categorías, recomendaciones personalizadas y colecciones curadas por editores en *New* [11].
  * **Qué elegir del listado oficial de Apple para un podcast inmobiliario:** No existe una categoría específica de "Inmobiliaria" en la lista oficial [14]. Las opciones compatibles disponibles son [14]:
    1. **Principal:** `Business` → subcategoría `Investing` (inversiones inmobiliarias) o `Entrepreneurship` (negocios/desarrollo) [14].
    2. **Secundaria:** `Leisure` → subcategoría `Home & Garden` (hogar/propiedades) o `News` → subcategoría `Business News` (actualidad del mercado) [14].
  * En el RSS, los nombres deben ir en inglés exacto y respetando mayúsculas/minúsculas (ej. `Kids &amp; Family`, nunca `family` en minúscula), y Apple los localiza automáticamente según el idioma y la región del oyente [9, 14-16].
* **Spotify:**
  * Tus categorías se definen por el campo `itunes:categories` del RSS (en Settings de Spotify for Creators), por lo que elijas al subir el show y por la **curaduría editorial** de Spotify [10].
  * **Regla clave de Charts:** A diferencia de Apple, para los *Top podcasts by category* (top 50 en países seleccionados), Spotify usa **únicamente la primera categoría** listada en tu feed RSS [17, 18]. Además, las categorías de los charts son distintas de las categorías curadas por editores en el resto de la app [18, 19].
* **YouTube:** En YouTube un podcast funciona como una **lista de reproducción (playlist)** designada como podcast en YouTube Studio (o conectada por RSS), cuyos episodios son los videos de esa lista [20]. Las fuentes del cuaderno **no mencionan** selección de categorías específicas para podcasts en YouTube.

---

### 2. Qué pesa en la búsqueda de cada plataforma y qué NO sirve

| Plataforma | Qué SÍ pesa / ayuda a ser encontrado | Qué NO sirve / qué evitar |
| :--- | :--- | :--- |
| **Apple Podcasts** | • **Metadatos:** nombre del programa, nombre del canal y título del episodio [1].<br>• **Popularidad:** cantidad de seguidores y reproducciones en Apple Podcasts [1].<br>• **Comportamiento del usuario:** alto *engagement*, como reproducir o seguir el show desde los resultados de búsqueda [1, 21].<br>• **Categorías (1ª y 2ª + subcategorías):** impulsan recomendaciones personalizadas, curaduría editorial y charts [11-13]. | • **Calificaciones, reseñas y compartidos (ratings, reviews, shares):** **NO** se tienen en cuenta en los resultados de búsqueda ni en los charts [1].<br>• **Nombres genéricos** o muy similares a shows existentes [2].<br>• **Emojis** y **títulos de episodios repetidos** [2].<br>• URLs de audio (`<enclosure>`) duplicadas en el RSS (Apple las ignora) [15]. |
| **Spotify** | • **Recuento de reproducciones (*play count*):** impacta directamente en los resultados de búsqueda (los shows nuevos aparecen más abajo al principio) [22].<br>• **Audiencia semanal, crecimiento y *engagement*:** determinan los charts diarios (Top, Trending y por categoría) [17].<br>• **Primera categoría del RSS:** define en qué chart por categoría podés aparecer [18]. | • **Esperar posicionamiento inmediato siendo nuevo:** tarda unas horas en aparecer y compite en desventaja por bajo *play count* inicial [22].<br>• **Enlaces `http`** en las notas del episodio (solo acepta `https`) [7].<br>• **Confiar en la 2ª categoría del RSS para charts:** Spotify solo toma la primera [18]. |
| **YouTube** | • **Designar la playlist como podcast** (o conectar el RSS): habilita **funciones de búsqueda mejoradas**, disponibilidad en **YouTube Music**, insignia de podcast, presencia en `youtube.com/podcasts` y recomendaciones a oyentes con intereses similares [20, 23].<br>• **Métricas de rendimiento y *Trends*:** YouTube Studio permite seguir impresiones, CTR, visualizaciones, fuentes de tráfico, tiempo de visualización y detectar qué busca la audiencia en la pestaña *Trends* [24-26]. | • **YouTube Shorts promocionales:** **NO** aparecen en YouTube Music [20].<br>• **Listas con contenido que no es propiedad del creador:** no son aptas para funciones de podcast [20].<br>• **Omitir aviso de patrocinios:** si hay contenido de marca o patrocinios incrustados, debés marcar la casilla correspondiente [27]. |

---

### 3. Diferencias principales entre las tres plataformas

1. **Estructura del producto:** Apple y Spotify consumen un **feed RSS** estándar (en tu caso desde Spotify for Creators) [10, 28]; en YouTube, el podcast es una **lista de reproducción** de videos (creada en Studio o alimentada por RSS) [20].
2. **Uso de las categorías del RSS:** Apple aprovecha **hasta dos categorías y sus subcategorías** para charts, curaduría editorial y recomendaciones [11-13]; Spotify usa **solo la primera categoría del RSS** para sus charts por categoría y separa eso de las categorías curadas por sus editores dentro de la app [18, 19].
3. **Señales de búsqueda explicitadas:** Apple detalla que ordena por coincidencia de metadatos (título de show, canal y episodio), seguidores/reproducciones y comportamiento desde la búsqueda, excluyendo explícitamente reseñas y calificaciones [1]; Spotify destaca el peso del *play count* en búsqueda [22]; YouTube destaca el acceso a búsqueda mejorada, recomendaciones y YouTube Music al configurar la lista como podcast [23].
4. **Cobertura de las fuentes sobre SEO de textos:** Las fuentes cargadas cubren con precisión qué hacer y evitar en títulos y categorías de **Apple**, pero **no contienen** guías sobre cómo redactar títulos, descripciones o palabras clave para los buscadores de **Spotify** y **YouTube** (ni sobre el peso de la descripción del show o notas del episodio en Apple).

🔍 Si querés completar la estrategia con las mejores prácticas de títulos, descripciones y palabras clave específicas para el buscador de **YouTube** y **Spotify**, puedo hacer una investigación en la web y traerte fuentes para que elijas si sumarlas al cuaderno. ¿Te gustaría?

---

## Decisiones que se desprenden (a confirmar por Vic)

1. **Números de episodio enteros: `1`, `2`, `3`.** Apple pide que en los campos de temporada y
   episodio NO vaya `01` ni `"Season One"`. Los archivos se llaman "CAP 01", pero eso es el
   nombre del archivo, no el metadato.
2. **La categoría principal es la decisión más cara**, porque Spotify arma sus charts **solo con
   la primera** del RSS, y Apple la usa para su página de categoría, charts y recomendaciones.
   No existe categoría "Inmobiliaria" en la lista oficial de Apple.
3. **Sin emojis** en el título del programa ni en los de los episodios.
4. **Títulos de episodio únicos**: nada de repetir "Detrás del Cartel — Episodio N".
5. **Enlaces `https` siempre** en las notas: Spotify rechaza `http`.
6. **Las reseñas no sirven** para que te encuentren en Apple. Pedirlas no mueve la aguja de la
   búsqueda (sí sirven como prueba social, que es otra cosa).
