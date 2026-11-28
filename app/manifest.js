// Next sirve esto solo en /manifest.webmanifest. Antes daba 404. No es una PWA instalable de
// verdad (no hay service worker): esto es sólo lo mínimo para que el ícono y el nombre salgan
// bien si alguien lo agrega a su pantalla de inicio (28-11-2026).
export default function manifest() {
  return {
    name: 'Detrás del Cartel — Podcast inmobiliario de Buenos Aires',
    short_name: 'Detrás del Cartel',
    description: 'Daniel Bryn y Víctor Miascovsky cuentan lo que pasa detrás de una operación inmobiliaria en Buenos Aires.',
    start_url: '/',
    display: 'standalone',
    background_color: '#06090e',
    theme_color: '#fbbf24',
    icons: [
      { src: '/icon.svg', type: 'image/svg+xml', sizes: 'any' },
      { src: '/apple-icon.png', type: 'image/png', sizes: '180x180' },
    ],
  }
}
