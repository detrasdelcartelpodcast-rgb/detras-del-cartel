/* Mismo motivo que app/privacidad/layout.jsx: `page.jsx` de /consultas es 'use client' y no
   puede exportar `metadata`. Sin este archivo heredaba el canonical de la portada (apuntando
   a "/") y el `<meta name="robots">` de servidor recién lo agregaba `src/Consultas.jsx` por
   su cuenta y en el cliente (28-11-2026, ver informe de auditoría).

   🔴 El buzón YA está fuera de Google por otras tres capas (X-Robots-Tag en next.config.mjs,
   Disallow en public/robots.txt, y la constraint de la base para las anónimas) — esto es una
   capa más, no la única. No tocar sin leer _Documentacion/LANZAMIENTO.md. */
export const metadata = {
  robots: { index: false, follow: false, noarchive: true, nosnippet: true },
  alternates: { canonical: '/consultas' },
}

export default function LayoutConsultas({ children }) {
  return children
}
