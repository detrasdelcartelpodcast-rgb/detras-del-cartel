# EL DÍA QUE SE LANZA — abrir el sitio a los buscadores

> **✅ ABIERTO el 28-11-2026**, antes del primer episodio (decisión de Vic: los 3 primeros ya
> están grabados y en edición, publicación en ~10 días; no tenía sentido seguir esperando con
> un dominio nuevo sin acumular nada). El bloque "Muy pronto: el primer episodio" lo carga el
> navegador por JS (`useEffect`, no SSR): la mayoría de los rastreadores de IA (GPTBot, ClaudeBot,
> PerplexityBot) no ejecutan JS y nunca lo ven; solo el renderizado de Googlebot podía verlo, y de
> forma transitoria. Verificado en vivo: sin `noindex` ni en el HTML ni en la cabecera, `robots.txt`
> sin `Disallow: /`, **el buzón sigue cerrado** (las 4 capas, intactas). Commit `99f41bf`.
>
> **Pendiente de Vic (no es código):** alta en Google Search Console + pedir indexación ahora, y
> volver a pedirla el día que salga el episodio 1 (fuerza un rastreo fresco con contenido real).

> Escrito el 11-10-2026, relevado contra el código y verificado contra la web publicada.
> **Hoy el sitio está CERRADO a Google a propósito.** Está en internet, funciona, se puede
> compartir el enlace y entra cualquiera que lo tenga — pero no aparece en las búsquedas.

## Por qué está cerrado

El podcast todavía no publicó su primer episodio. Si Google entrara hoy, indexaría una página
que dice «Muy pronto: el primer episodio» y esa sería la primera impresión que daría el sitio
durante semanas, porque **lo que Google guarda no se borra cuando vos cambiás la página**: tarda
en volver a pasar. Es más barato abrirle la puerta el día que hay algo adentro.

🔴 **La decisión es de Vic y la fecha también.** Esto no se abre «por las dudas» ni «mientras
tanto»: se abre el día del primer episodio.

---

## Lo que hay que cambiar: son TRES cosas

El sitio está cerrado por **cuatro capas distintas**, y eso es a propósito — si una falla, las
otras siguen. Tres se abren y **una se queda**.

### 1. `app/layout.jsx` — lo que dice el HTML de cada página

```js
export const metadata = {
  title: 'Detrás del Cartel',
  description: 'Podcast inmobiliario',
  // Mientras el podcast no lance, el sitio entero está cerrado a los buscadores.
  // AL LANZAR: sacar este bloque de acá y el `Disallow: /` de public/robots.txt.
  robots: { index: false, follow: false, nocache: true },   // ← BORRAR ESTA LÍNEA
}
```

**Qué hace hoy:** pone `<meta name="robots" content="noindex, nofollow, nocache">` dentro del
HTML de todas las páginas. Es la señal que lee Google cuando ya entró a la página.

**Al lanzar:** borrar la línea entera y el comentario de arriba.

### 2. `next.config.mjs` — la cabecera que viaja con cada respuesta

En la lista `COMUNES`, la primera línea:

```js
const COMUNES = [
  { key: 'X-Robots-Tag', value: 'noindex, nofollow, noarchive' },   // ← BORRAR ESTA LÍNEA
  { key: 'X-Content-Type-Options', value: 'nosniff' },
  ...
]
```

**Qué hace hoy:** manda la misma orden en la cabecera de la respuesta, antes de que el navegador
mire el HTML. Es la más fuerte de las tres: vale incluso para archivos que no son páginas.

⚠️ **Borrar SÓLO esa línea.** Las otras cinco de esa lista son las de seguridad y no se tocan.

### 3. `public/robots.txt` — el cartel de la entrada

```
# Hoy el sitio entero está cerrado a los buscadores (todavía no se lanzó).
User-agent: *
Disallow: /                      ← BORRAR ESTA LÍNEA (y el comentario de arriba)

# AL LANZAR: se borra el "Disallow: /" de arriba, pero ESTAS DOS LÍNEAS QUEDAN.
# El buzón tiene consultas de personas y nunca se indexa.
Disallow: /consultas
Disallow: /api/
```

**Qué hace hoy:** le dice al robot que no entre a ninguna parte. Es lo primero que lee, antes de
pedir una sola página.

**Al lanzar:** borrar `Disallow: /` y su comentario. **Las dos líneas de abajo quedan.**

### ✅ Esta lista está PROBADA, no supuesta

El 11-10-2026 se aplicaron los tres cambios **en seco** —en la máquina, sin publicar—, se compiló
y se midió el resultado. Dio exactamente esto:

| | Resultado |
|---|---|
| La portada | ✅ sin etiqueta `robots` en el HTML y sin cabecera `X-Robots-Tag` → **abierta** |
| `/consultas` | ✅ `X-Robots-Tag: noindex, nofollow, noarchive, nosnippet` + `Cache-Control: no-store` → **sigue cerrado** |
| `/api/episodios` | ✅ `X-Robots-Tag: noindex, nofollow` → **sigue cerrado** |
| `robots.txt` | ✅ queda sólo `Disallow: /consultas` y `Disallow: /api/` |

Después se revirtió todo. **Si el día del lanzamiento el resultado no es ese, algo cambió en el
medio: parar y revisar antes de publicar.**

---

## 🔴 LO QUE NO SE TOCA NUNCA — cuatro cosas

El buzón tiene consultas de personas con su nombre, su mail y su teléfono. **Que esa página
nunca aparezca en Google no es una preferencia, es la obligación que asumimos en la política de
privacidad.** Está protegido por cuatro capas independientes y **las cuatro se quedan**:

| Dónde | Qué dice | Por qué queda |
|---|---|---|
| `public/robots.txt` | `Disallow: /consultas` y `Disallow: /api/` | El robot ni siquiera pide la página |
| `next.config.mjs` (regla de `/consultas`) | `X-Robots-Tag: noindex, nofollow, noarchive, nosnippet` + `Cache-Control: no-store` | Si igual entra, se le dice que no la guarde — ni un fragmento |
| `next.config.mjs` (regla de `/api/:path*`) | `X-Robots-Tag: noindex, nofollow` | Los endpoints tampoco se indexan |
| `src/Consultas.jsx` (líneas ~92-93) | Escribe una etiqueta `robots` al abrir la página | Cuarta red, puesta desde la propia pantalla |

📌 **`/privacidad` SÍ se indexa** y conviene que así sea: es la página que respalda el
formulario. No tiene ninguna regla propia, así que al abrir el sitio queda abierta sola.

---

## Cómo verificar que quedó bien, el mismo día

Tres comandos. Lo que tiene que dar:

```bash
# 1. La portada YA NO debe decir noindex, ni en el HTML ni en la cabecera
curl -s https://detrasdelcartel.com/ | grep -i 'name="robots"'     # → sin resultados
curl -sI https://detrasdelcartel.com/ | grep -i 'x-robots-tag'     # → sin resultados

# 2. El buzón TIENE que seguir cerrado
curl -sI https://detrasdelcartel.com/consultas | grep -i 'x-robots-tag'
# → x-robots-tag: noindex, nofollow, noarchive, nosnippet

# 3. El cartel de la entrada
curl -s https://detrasdelcartel.com/robots.txt
# → NO debe estar "Disallow: /"  ·  SÍ deben estar /consultas y /api/
```

🔴 **El paso 2 es el que importa.** Si al abrir el sitio se abre también el buzón, quedan
expuestas consultas de personas. **Si el paso 2 falla, volver atrás el deploy y revisar antes de
seguir.**

Después, en Google Search Console: dar de alta `detrasdelcartel.com` y pedir la indexación de la
portada. Sin eso puede tardar semanas en pasar solo.

---

## ✅ EL SEO YA ESTÁ HECHO — esperando detrás de la puerta cerrada

**Decisión de Vic (11-10-2026): hacer todo el SEO ahora, con el sitio todavía cerrado, para que
el día del lanzamiento haya que tocar UNA sola cosa.** Está hecho y verificado:

| Qué | Dónde vive | Estado |
|---|---|---|
| Título y descripción, con la ciudad | `app/layout.jsx` | ✅ `Detrás del Cartel — Podcast inmobiliario de Buenos Aires` |
| Canónica, siempre sin www | `app/layout.jsx` → `alternates` | ✅ |
| Vista previa al compartir | `app/layout.jsx` → `openGraph` + `twitter` | ✅ las 6 etiquetas |
| La imagen de 1200×630 | `app/opengraph-image.png` | ✅ armada desde el banner de YouTube |
| Datos estructurados | `app/datos-estructurados.js` | ✅ PodcastSeries + los 2 conductores + la zona |
| Sitemap | `app/sitemap.js` | ✅ sólo `/` y `/privacidad` |
| «Buenos Aires» en el texto visible | `src/App.jsx` → `headerSubtitle` | ✅ |

### Lo geográfico, que era el agujero grande

Antes la palabra **«Buenos Aires» no aparecía ni una vez** en todo el sitio. Un podcast sobre el
mercado porteño que nunca dice dónde está no lo encuentra nadie que pregunte por la zona. Se
resolvió en los dos lugares que hacían falta:

1. **En el texto visible**, en el subtítulo del encabezado —que está en todas las páginas—.
   Es lo que importa para las IA: **citan la prosa, no las etiquetas ocultas.**
2. **En los datos estructurados**, con `spatialCoverage` (CABA y Gran Buenos Aires).

No se tocaron los textos de la portada: están trabajados y consensuados, y meterles la ciudad
los hubiera forzado.

### Lo que NO se puede hacer todavía

- **El feed RSS en los datos estructurados.** Nace al publicar el primer episodio en Spotify for
  Creators. Agregando `webFeed`, Google puede mostrar el reproductor en los resultados.
- **Dar de alta el dominio en Google Search Console** y pedir la indexación. Tiene sentido
  recién con el sitio abierto; sin eso puede tardar semanas en pasar solo.

### Verificado el 11-10-2026

Título, descripción, canónica, las 6 etiquetas de vista previa, el bloque de datos estructurados
(se lee, es JSON válido y declara PodcastSeries + 2 Person + WebSite), `sitemap.xml` en 200 y la
imagen de vista previa en 200. **Y lo que podía fallar en silencio:** el bloque de datos es un
script dentro del HTML y la CSP del sitio no permite scripts sin firma — se comprobó en el
navegador que **no lo bloquea** (los bloques de datos no son programas) y que la página sigue
despertando. Las capturas: todo idéntico salvo la portada, que creció 16-24 px por el emblema
nuevo del encabezado.

🔒 **Y lo más importante: el sitio SIGUE CERRADO.** `noindex, nofollow, nocache`, comprobado
después de todos estos cambios.

---

## El resto del lanzamiento, que no es de buscadores

Esto vive en el `HANDOVER.md`, sección de pendientes. Lo nombro acá para que no se pisen:

- Publicar el primer episodio en YouTube (público, 16:9, título que empiece con `#1 · `).
  La web lo levanta sola: no hay que tocar nada del código.
- Publicar el programa en Spotify for Creators — recién ahí nace el feed RSS.
- Enviar el feed a Apple Podcasts y pegar el enlace cuando lo asignen.
- Pasar la cuenta de Instagram a pública.
- Repetir el `/security-review` con el sitio ya abierto.

---

## El interruptor de emergencia

Si algo sale mal el día del lanzamiento y hay que **ocultar todo rápido**, en `src/App.jsx`:

```js
sitio: { publicarCompleto: true },    // ← poner en false
```

En `false`, la web publicada muestra sólo el logo y una barra roja de «SITIO EN CONSTRUCCIÓN».
Se cambia el valor y se publica. No borra nada: es una cortina, no una demolición.
