/* ============================================================================
   LA CSP, ESCRITA EN UN SOLO LUGAR

   La cabecera de seguridad la arma `proxy.js` en cada visita, pero el TEXTO se
   escribe acá por un motivo práctico: así se puede probar sola, sin levantar el
   servidor ni cargar Next. Cada línea que se afloja trabajando tiene una prueba
   que comprueba que en producción sigue cerrada (`tools/probar-episodios.mjs`).

   ⚠️ La CSP se define ACÁ y en ningún otro lado. Si además quedara declarada en
   `next.config.mjs`, el navegador recibiría dos y aplicaría la intersección de
   las dos, que es la forma más confusa que hay de romper un sitio.
============================================================================ */

const SUPABASE = 'https://wdvvsrikmyorfiimqrkk.supabase.co'

/* 🔴 LAS LÍNEAS QUE SE AFLOJAN TRABAJANDO, Y POR QUÉ. En producción, todas cerradas.

   1 y 2 · `frame-src` y `frame-ancestors`. La barra de desarrollo muestra la vista de
   tablet y de celular metiendo la propia página dentro de un marco (un iframe a
   `/?simulating=true`). Esas dos reglas dicen qué se puede meter en un marco y quién puede
   meter a esta página en uno. En producción están cerradas a propósito —es la defensa
   contra que alguien monte esta web dentro de la suya para engañar a un visitante— y así se
   quedan. (No existían antes de la migración: con Vite las cabeceras vivían en
   `vercel.json` y sólo regían en producción, así que el simulador se quedó sin marco al
   traerlas acá — Vic, 11-10-2026.)

   3 · `script-src 'unsafe-eval'`. React lo necesita en modo desarrollo para armar el visor
   de errores —«React requires eval() in development mode… React will never use eval() in
   production mode», dice el propio aviso—. Sin esto, cuando hay un error de verdad, en vez
   del error se ve una queja de seguridad y el error real queda tapado: pasó el 11-10-2026
   con un `faltaPaso is not defined`.

   4 · `img-src blob:`. Por el panel de Episodios: las miniaturas viven en iCloud, fuera de
   la web, y el permiso para leerlas viaja en una cabecera propia (el candado que impide
   pedirlas desde cualquier otro sitio). Una etiqueta <img> no manda cabeceras, así que la
   imagen se trae por fetch y se muestra desde la memoria del navegador, que es una
   dirección `blob:`. Sin esta línea el navegador la bloquea y la vista previa queda en
   gris: comprobado el 10-12-2026 con el navegador de verdad. En la web publicada no hace
   falta, porque ahí no existe ni el panel ni el endpoint que sirve las imágenes (404). */
export function construirCsp({ nonce, enDesarrollo }) {
  return [
    "default-src 'self'",
    enDesarrollo ? "img-src 'self' data: blob:" : "img-src 'self' data:",
    // Las hojas de estilo sí llevan 'unsafe-inline', igual que hoy en producción:
    // Tailwind y React escriben estilos dentro del HTML y un estilo no ejecuta nada.
    "style-src 'self' 'unsafe-inline'",
    // https://challenges.cloudflare.com: el widget de Turnstile (anti-spam del formulario,
    // 28-11-2026). Necesita permiso para cargar SU script y para abrir SU iframe del desafío.
    enDesarrollo
      ? `script-src 'self' 'unsafe-eval' 'nonce-${nonce}' https://challenges.cloudflare.com`
      : `script-src 'self' 'nonce-${nonce}' https://challenges.cloudflare.com`,
    `connect-src 'self' ${SUPABASE}`,
    enDesarrollo
      ? "frame-src 'self' https://www.youtube-nocookie.com https://challenges.cloudflare.com"
      : 'frame-src https://www.youtube-nocookie.com https://challenges.cloudflare.com',
    "object-src 'none'",
    "base-uri 'self'",
    // El salto a Google del login del buzón sale por acá.
    "form-action 'self' https://accounts.google.com",
    enDesarrollo ? "frame-ancestors 'self'" : "frame-ancestors 'none'",
  ].join('; ')
}
