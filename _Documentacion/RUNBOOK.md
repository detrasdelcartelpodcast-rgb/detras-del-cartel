# RUNBOOK — Detrás del Cartel

## Correr en local
- Doble clic en `start.command`, o "▶ Abrir" en el panel del 8002 (`http://localhost:8002`). Se ve en `http://localhost:5173`.
- Manual: `npm install` y `npm run dev -- --host 127.0.0.1 --port 5173 --strictPort`.
- Frenar: `lsof -ti:5173 | xargs kill` (por puerto, nunca `pkill`).
- En local, `/api/episodios` funciona sin clave usando el feed (roto) → aparece "Muy pronto". Para probar con la clave real: `YOUTUBE_API_KEY=… npm run dev` (solo en esa terminal; **nunca** guardarla en un archivo del repo).
- Probar otro canal solo en tu Mac: `YOUTUBE_CHANNEL_ID=UC… npm run dev` (jamás subirlo a Vercel).
- Vistas útiles: `?demo=1` (episodios de ejemplo), `?produccion=1` (vista en construcción).

## Pruebas
- `npm run probar` → 33 pruebas del servidor (sin red).
- `npm run build` → `dist/`. Verificar que no viajen ejemplos: `cat dist/assets/*.js | grep -c "demoAAAAAA"` debe dar 0.

## Publicar
1. Commit local. 2. `/security-review` (regla fija). 3. `git push origin main` (usa la clave SSH `github-cartel`). 4. Vercel despliega solo (~30 s). 5. Verificar en vivo: `https://detras-del-cartel.vercel.app/api/episodios` y la página.
- **Volver atrás:** `git revert <commit>` + push (o `git reset --hard <commit>` en local y `git push --force` solo si Vic lo autoriza). Puntos de retorno con tag: `checkpoint-antes-de-logos`.
- **Ocultar todo rápido:** `siteConfig.sitio.publicarCompleto = false` en `src/App.jsx` y push.

## Subir un episodio nuevo (Vic)
🔴 **DEROGADO el 10-12-2026. El procedimiento entero está en `MODULO_EPISODIOS.md` §7** y se
hace desde la pantalla 🎬 Episodios de `localhost:5173`, no a mano en Studio.

Lo que cambió respecto de lo que decía acá:
- **Ya no se sube a mano**: el botón sube por la API de YouTube (video, miniatura, subtítulos,
  capítulos y lista), y queda **privado** hasta mirarlo. Nada de arrastrar archivos a Studio.
- **El título va con el gancho adelante y el número al final**: `El 95% no se vende: la decisión
  del precio | Detrás del Cartel #1`. El `#N · ` adelante se comía el dato en el celular.
- **La descripción la arma `tools/plataformas.py`**, una versión por plataforma, y hay un freno
  que corta la subida si quedó algo a medio escribir.
- **Cadencia: uno cada 15 días** (Vic, 10-12). No salen los tres juntos.

Sigue valiendo: la web lee el canal y muestra los **públicos**; aparece en ~5 min; para sacar
uno de la web se lo pasa a Privado o No listado.

## Cuentas y variables
- **GitHub** `detrasdelcartelpodcast-rgb` (SSH `github-cartel`), **Vercel** equipo `detrasdelcartel`, **Google Cloud** proyecto `detras-del-cartel`, **Supabase** proyecto `detras-del-cartel` (`wdvvsrikmyorfiimqrkk`).
- Variables en Vercel (Production): `YOUTUBE_API_KEY`, `VITE_SUPABASE_URL`, `VITE_SUPABASE_PUBLISHABLE_KEY` y `SUPABASE_SECRET_KEY`. Cambiar alguna: Settings → Environment Variables → editar → **Redeploy** (solo aplica a despliegues nuevos).
- En la Mac, las mismas viven en `.env.local` (ignorado por git). Plantilla: `.env.example`.

## Publicar el sitio — botón (27-09-2026)
En `localhost:5173`, la barra flotante de desarrollo tiene un botón 🚀 que hace todo: comprueba
la rama, busca claves y archivos prohibidos en lo que se va a subir, corre las 33 pruebas,
compila, revisa el paquete compilado, hace el commit con el mensaje que escribas, sube a
GitHub y **verifica en vivo** que Vercel ya sirva esa versión. Frena en el primer problema sin
publicar nada. Pide tildar que se corrió `/security-review`: **eso no lo reemplaza el botón**.

## El buzón de consultas
Operación, variables, seguridad y pendientes: **`MODULO_CONSULTAS.md`**. Lo mínimo:
`/consultas` con el Gmail del podcast; el borde rojo son los que esperan respuesta; ⏰ Vencidas
son los que tienen fecha pasada; nada se borra (papelera con restaurar); todo se baja a Excel.
- **Rotar una clave:** ver `SEGURIDAD.md` → "Si se compromete la clave", y `MODULO_CONSULTAS.md` para las de Supabase.

## 🚀 DÍA DE LANZAMIENTO — ✅ HECHO EL 10-12-2026
**Las tres plataformas están encendidas y el CAP 01 publicado en las tres.** Esta lista queda
como registro; para publicar un episodio se usa `MODULO_EPISODIOS.md` §7.

| | |
|---|---|
| YouTube | https://youtu.be/6RlbgN5UPXs · lista marcada como podcast |
| Spotify | https://open.spotify.com/show/1ksoLOg5L9V1VlKSNnZz2b |
| Apple | https://podcasts.apple.com/podcast/id6845735157 (alta aprobada el mismo día) |
| Web | detrasdelcartel.com · los tres botones conectados |

Diferencias entre lo que decía este plan y lo que pasó de verdad:
- En Spotify se sube el **MP4, no el audio**: Spotify entrega video ahí y **genera el audio**
  para el RSS (verificado: `audio/mpeg`, 21,7 MB). No hay que subir un MP3 a ningún lado.
- Spotify pide **dos imágenes** (portada cuadrada + miniatura 16:9), no una.
- **Los minutos SÍ van** en la descripción de Spotify: los convierte en capítulos.
- Apple deja marcar **una sola categoría** (quedó Business) y **no tiene banner**.
- El enlace de Apple en la web va **sin país**, no `/ar/`.

<details><summary>El plan original, tal como estaba escrito</summary>

**Antes:** tener 2-3 episodios (o un tráiler) grabados; Daniel valida bios/"Juntos"/Mito.
1. **Spotify for Creators** (`creators.spotify.com/home` → "Continuar con Google"): subir el/los episodio(s) (audio; video opcional) y publicar (o PROGRAMAR la fecha). El programa se hace público y nace el feed RSS. Sin traducción de Chrome.
2. **Feed RSS:** https://creators.spotify.com/pod/show/1ksoLOg5L9V1VlKSNnZz2b/podcast/distribution → copiar la dirección del feed.
3. **Apple Podcasts Connect** (https://podcastsconnect.apple.com/my-podcasts): **Añadir programa → con un feed RSS** → pegar el feed → validar → enviar. Aprobación: unos días. **Anotar el número (Apple ID del programa) que se ve en la página del programa** → enlace `https://podcasts.apple.com/ar/podcast/id<NÚMERO>` (copiar y pegar, no transcribir).
4. **YouTube Studio:** subir el video (16:9, PÚBLICO, título `#1 · …`, 2 líneas de resumen arriba + texto fijo). Pasar el video de prueba a borrar.
5. **Web:** pegar el enlace de Apple en `src/App.jsx` → `siteConfig.channels` (`id: "apple"`, `url`); confirmar con un clic que el enlace de Spotify abre el programa (Compartir → Copiar enlace al programa); `npm run probar` (33 OK); `npm run build`; **`/security-review`**; `git push origin main`.
6. **Verificar en vivo:** `curl -s https://detras-del-cartel.vercel.app/api/episodios` → 200 con el/los episodios; el bloque "Último episodio" con reproductor, título, fecha y duración; tarjetas Spotify y Apple activas; 0 violaciones de CSP; modo día (crema) y noche.
7. **Lanzamiento público:** quitar `noindex` (meta en `index.html`, `public/robots.txt`, header `X-Robots-Tag` en `vercel.json`) y redeployar; hacer pública la cuenta de Instagram y cargar la bio; conectar el dominio (sección de abajo) y actualizar bios y banner con `detrasdelcartel.com`; repetir `/security-review`.
8. **Registrar** en HANDOVER, neurona del Brain y memoria.

</details>

## Conectar el dominio `detrasdelcartel.com` — ✅ HECHO
El sitio responde en `https://detrasdelcartel.com`, abierto a los buscadores desde el 28-11
(sin `noindex` y sin `X-Robots-Tag`; `/consultas` sigue fuera del índice). Los pasos quedan
escritos por si hay que repetirlos.

1. Vercel → proyecto → Settings → Domains → agregar `detrasdelcartel.com` (y `www`). Vercel muestra los registros DNS exactos.
2. Hostinger → Dominios → DNS / zona DNS: reemplazar los registros del "dominio estacionado" (A del dominio y CNAME de `www`) por los que indicó Vercel. El dominio no tiene MX (no se corta ningún correo).
3. Esperar la propagación (minutos a horas) y verificar HTTPS. Los headers de `vercel.json` aplican igual.
4. 🔴 **Supabase → Authentication → URL Configuration:** cambiar **Site URL** a `https://detrasdelcartel.com` y dejar la de Vercel en **Redirect URLs**. Si no se hace, el login del buzón rebota.

## Regenerar el banner de YouTube
`python3 tools/componer-banner-youtube.py` (editar la ruta de la imagen fuente dentro del script). Salida 2560×1440 con todo el contenido dentro de la zona segura de 1546×423.

## Exportar logos desde Stitch
Seleccionar la pantalla → Exportar → `.zip` → `screen.png` (1024 px). Renombrar al bajarlo. Pedir **imagen**, no "React/SVG" (ver `HANDOVER.md`, trampas).

## Backup
**Resuelto el 01-10-2026** (antes decía "decisión pendiente"): la app entró al Disaster Recovery
de iCloud como todas las demás.
- **ZIP semanal** del código con `node_modules` (sin `.git` ni `.next`) →
  `Disaster Recovery Backup/detras-del-cartel/detras-del-cartel_app_YYYY-MM-DD.zip`, 3 versiones.
- **`.env.local`** → dentro de `Secrets/envs_YYYY-MM-DD.tar.gz` (es lo único que no está en GitHub).
- Lo arma `_scripts/backup_inmovalue.sh`: la app está en la lista única `APPS_BACKUP`.
- El código además vive en el repo privado de GitHub (`detrasdelcartelpodcast-rgb`).

🔴 **PENDIENTE — la base del buzón de consultas NO tiene backup.** Este proyecto usa su **propio**
Supabase (`wdvvsrikmyorfiimqrkk`), distinto del de Inmovalue. El dump diario del backup cubre
sólo la base de `inmovalue-crm`, así que las consultas que entran por `/consultas` (datos de
personas reales) hoy dependen únicamente de Supabase. Para cubrirlo hace falta la cadena de
conexión PostgreSQL de ese proyecto (Supabase → Settings → Database → Connection string) en
`~/.inmovalue_secrets` como `PG_BACKUP_URL_CARTEL`.
