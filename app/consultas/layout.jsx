/* Mismo motivo que app/privacidad/layout.jsx: `page.jsx` de /consultas es 'use client' y no
   puede exportar `metadata`. Sin este archivo heredaba el canonical de la portada (apuntando
   a "/") y el `<meta name="robots">` de servidor recién lo agregaba `src/Consultas.jsx` por
   su cuenta y en el cliente (28-11-2026, ver informe de auditoría).

   🔴 Este `noindex` AHORA ES EL QUE MANDA (2-12-2026). Antes `public/robots.txt` tenía
   `Disallow: /consultas`, y eso jugaba en contra: al prohibirle a Google leer la página,
   nunca veía el noindex y podía listar la dirección igual si alguien la enlazaba (es lo que
   pasó con la portada). Ahora a los buscadores se los deja entrar para que lean esto y la
   excluyan en firme; a los rastreadores de IA se los sigue bloqueando por nombre en
   robots.txt, porque a ellos el noindex no los obliga.
   Las otras capas: X-Robots-Tag en next.config.mjs, `Cache-Control: no-store`, y sobre todo
   el login —sin sesión autorizada la base no entrega ninguna fila, así que lo único que ve
   un rastreador es el botón "Entrar con Google"—.
   No tocar sin leer _Documentacion/LANZAMIENTO.md. */
export const metadata = {
  robots: { index: false, follow: false, noarchive: true, nosnippet: true },
  alternates: { canonical: '/consultas' },
}

export default function LayoutConsultas({ children }) {
  return children
}
