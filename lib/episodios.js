/* Reglas sueltas del módulo de Episodios que conviene poder probar solas.
   El resto (leer la carpeta, correr los programas) vive en
   `app/api/episodios-local/[accion]/route.js`, que sólo existe trabajando. */

/**
 * ¿La prueba que hay guardada corresponde a la miniatura que hay hoy?
 *
 * 🔴 No alcanza con que el archivo de la prueba exista. Si se rehace la miniatura después
 * de haberla probado, la prueba quedó vieja: muestra una imagen que ya no es la que se va
 * a subir. Ahí el semáforo tiene que apagarse. Pasó el 10-12-2026: Vic rehizo la miniatura
 * del CAP 01 y la pantalla seguía diciendo «✓ PROBADA».
 *
 * @param {number} cuandoPrueba   fecha del archivo _PRUEBA.jpg en milisegundos (0 si no está)
 * @param {number} cuandoMiniatura fecha del archivo de la miniatura en milisegundos
 */
export function pruebaVigente(cuandoPrueba, cuandoMiniatura) {
  return cuandoPrueba > 0 && cuandoPrueba >= cuandoMiniatura
}
