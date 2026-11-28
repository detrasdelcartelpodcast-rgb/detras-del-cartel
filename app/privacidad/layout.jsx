/* `page.jsx` de /privacidad es 'use client' (para el botón de día/noche), así que no puede
   exportar `metadata` — eso solo lo puede hacer un Server Component. Sin este archivo,
   /privacidad heredaba el metadata de la portada entero: mismo <title>, y peor, el mismo
   canonical (apuntando a "/"), lo que le decía a Google que esta página ES la portada
   (28-11-2026, ver informe de auditoría). */
export const metadata = {
  title: 'Privacidad · Detrás del Cartel',
  description: 'Qué hacemos con los datos de quien escribe desde el formulario de Detrás del Cartel.',
  alternates: { canonical: '/privacidad' },
}

export default function LayoutPrivacidad({ children }) {
  return children
}
