import { useEffect, useState } from 'react';

// Modo día / noche. Arranca SIEMPRE en noche (el de la marca) y recuerda la elección del
// visitante si la cambia con el botón. Sin scripts inline (compatible con la CSP).
/* El nombre cambió a '-2' el 2-12-2026 a propósito: al pasar el modo noche a ser el
   predeterminado, había que descartar las elecciones guardadas de antes. Quien tuviera
   'claro' recordado (por haber probado el botón) seguía viendo la web clara y parecía
   que el cambio no funcionaba. Con el nombre nuevo, todos arrancan en negro una vez y
   el que toque el botón vuelve a quedar con su elección. */
const KEY = 'dc-theme-2';

function guardado() {
  try {
    const v = localStorage.getItem(KEY);
    return v === 'light' || v === 'dark' ? v : null;
  } catch {
    return null;
  }
}

function inicial() {
  /* 🔴 SIEMPRE arranca en modo noche, en celular y en computadora, SIN mirar el modo del
     dispositivo (Vic, 2-12-2026). Antes se respetaba `prefers-color-scheme`, así que a quien
     tuviera el teléfono en modo claro la web se le abría clara: el negro es el modo de la
     marca y tiene que ser lo primero que se ve.
     Lo único que lo cambia es que el visitante toque el botón de día/noche: esa elección sí
     se recuerda y manda por encima de esto. */
  return guardado() ?? 'dark';
}

export function useTheme() {
  /* 🔴 ARRANCA SIEMPRE EN 'dark', NO EN LO QUE PREFIERE EL VISITANTE (11-10-2026, al pasar a
     Next). Con Vite la página se armaba entera en el navegador, así que `inicial()` podía leer
     localStorage y matchMedia desde el primer render. Next arma el HTML en el SERVIDOR, donde
     no existe ninguno de los dos: leerlos ahí rompe el build («window is not defined»).
     Y aunque se los esquivara, el servidor no puede saber qué modo prefiere el visitante, así
     que el HTML y el navegador dirían cosas distintas.
     Por eso: se arranca en el modo noche —que es el de la marca y el que ve la mayoría— y en
     cuanto el componente vive en el navegador se corrige al que corresponda. */
  const [theme, setTheme] = useState('dark');

  useEffect(() => { setTheme(inicial()); }, []);

  useEffect(() => {
    document.documentElement.classList.toggle('light', theme === 'light');
  }, [theme]);

  // Si el modo cambia en otra pestaña o en la vista de dispositivo simulado, se sincroniza.
  useEffect(() => {
    const onStorage = (e) => {
      if (e.key === KEY && (e.newValue === 'light' || e.newValue === 'dark')) setTheme(e.newValue);
    };
    window.addEventListener('storage', onStorage);
    return () => window.removeEventListener('storage', onStorage);
  }, []);

  const toggle = () =>
    setTheme((t) => {
      const next = t === 'light' ? 'dark' : 'light';
      try { localStorage.setItem(KEY, next); } catch { /* sin almacenamiento: solo dura la visita */ }
      return next;
    });

  return [theme, toggle];
}
