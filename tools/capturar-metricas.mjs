/* Captura automática de métricas del podcast (14-12-2026). La corre launchd dos veces por día
   (~/Library/LaunchAgents/com.detrasdelcartel.metricas.plist). Hace lo mismo que el botón
   «Actualizar» del panel de Reels → Métricas, sin depender de que el servidor esté abierto:
   Zernio (Instagram y TikTok) → datos-reels/metricas.jsonl · YouTube (+ retención si hay permiso) → datos-reels/metricas_podcast.jsonl.
   Uso: node --env-file=.env.local tools/capturar-metricas.mjs   (desde la carpeta de la app) */
import { traerMetricas, traerYouTube } from '../lib/reels.js'

const hora = new Date().toLocaleString('es-AR', { timeZone: 'America/Argentina/Buenos_Aires', hour12: false })
let fallas = 0
try { await traerMetricas(); console.log(hora, 'Zernio OK') } catch (e) { fallas++; console.log(hora, 'Zernio ERROR:', e.message) }
try { const f = await traerYouTube(); const ep = f.filter((x) => x.tipo === 'episodio'); console.log(hora, `YouTube OK: ${ep.length} episodios · retención: ${ep[0]?.retencion_estado ?? '-'}`) } catch (e) { fallas++; console.log(hora, 'YouTube ERROR:', e.message) }
process.exit(fallas === 2 ? 1 : 0)
