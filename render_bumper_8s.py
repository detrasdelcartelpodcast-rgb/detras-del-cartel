import os, sys, math, time, subprocess
from PIL import Image, ImageDraw, ImageFilter
import numpy as np

print("=== INICIANDO RENDER BUMPER 8.8s (DESDE SILENCIO TRAS 'PAPEL' HASTA EL FINAL) ===")
start_time = time.time()

# 1. Preparar audio exacto de DetrasDelCartel_2126_Track3.mp3
AUDIO_SOURCE = "/Users/victormiascovsky/Library/Mobile Documents/com~apple~CloudDocs/Personales/Detras del cartel/Jingles/DetrasDelCartel_2126_Track3.mp3"
AUDIO_CUT = "/tmp/detras_track3_8_8s.wav"

cmd_audio = [
    "/opt/homebrew/bin/ffmpeg", "-y",
    "-ss", "11.68",
    "-to", "20.473",
    "-i", AUDIO_SOURCE,
    "-af", "afade=t=in:st=0:d=0.04",
    "-ar", "48000",
    "-ac", "2",
    AUDIO_CUT
]
subprocess.run(cmd_audio, check=True)

# Duración exacta
cmd_probe = ["/opt/homebrew/bin/ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", AUDIO_CUT]
AUDIO_DURATION = float(subprocess.check_output(cmd_probe, text=True).strip())
print(f"Duración exacta del audio cortado: {AUDIO_DURATION:.3f} s")

# 2. Setup dimensiones y FPS
FPS = 60
TOTAL_FRAMES = int(math.ceil(FPS * AUDIO_DURATION)) # ~528 frames
W, H = 1920, 1080
cx, cy = W // 2, H // 2

OUTPUT_DIR = "/Users/victormiascovsky/Library/Mobile Documents/com~apple~CloudDocs/Personales/Detras del cartel/Grabacion"
FINAL_MP4_8S = os.path.join(OUTPUT_DIR, "DetrasDelCartel_Intro_Bumper_8s.mp4")
FINAL_MP4_DEF = os.path.join(OUTPUT_DIR, "DetrasDelCartel_Intro_Bumper_7s.mp4")
DOWNLOADS_MP4_8S = "/Users/victormiascovsky/Downloads/DetrasDelCartel_Intro_Bumper_8s.mp4"
DOWNLOADS_MP4_DEF = "/Users/victormiascovsky/Downloads/DetrasDelCartel_Intro_Bumper_7s.mp4"
DOWNLOADS_MP3 = "/Users/victormiascovsky/Downloads/DetrasDelCartel_Track3_Final_8.8s.mp3"

# Copiar audio limpio a Downloads
subprocess.run(["/opt/homebrew/bin/ffmpeg", "-y", "-i", AUDIO_CUT, "-c:a", "libmp3lame", "-b:a", "320k", DOWNLOADS_MP3], check=True)

# 3. Cargar capas de máxima calidad
LOGO_BASE = "/Users/victormiascovsky/Antigravity/PROYECTOS_APPS/detras-del-cartel/src/assets/logos/12-emblema-cobrizo-final-TRANSPARENTE-764.png"
emblem_764 = Image.open(LOGO_BASE).convert("RGBA")

target_emblem_size = 750
emblem_scaled = emblem_764.resize((target_emblem_size, target_emblem_size), Image.Resampling.LANCZOS)
emblem_x = cx - target_emblem_size // 2
emblem_y = cy - target_emblem_size // 2

mic_layer_orig = Image.open("/Users/victormiascovsky/Antigravity/PROYECTOS_APPS/detras-del-cartel/src/assets/logos/layer_mic.png").convert("RGBA")
sign_layer_orig = Image.open("/Users/victormiascovsky/Antigravity/PROYECTOS_APPS/detras-del-cartel/src/assets/logos/layer_sign_perfect2.png").convert("RGBA")

s1024 = target_emblem_size / 1024.0
mic_w = int(mic_layer_orig.width * s1024)
mic_h = int(mic_layer_orig.height * s1024)
mic_scaled = mic_layer_orig.resize((mic_w, mic_h), Image.Resampling.LANCZOS)

sign_w = int(sign_layer_orig.width * s1024)
sign_h = int(sign_layer_orig.height * s1024)
sign_scaled = sign_layer_orig.resize((sign_w, sign_h), Image.Resampling.LANCZOS)

rest_mic_x = emblem_x + int(585 * s1024)
rest_mic_y = emblem_y + int(325 * s1024)
sign_x = emblem_x + int(85 * s1024)
sign_y = emblem_y + int(130 * s1024)

# Fondo premium de alta gama
bg_base = Image.new("RGBA", (W, H), (7, 10, 17, 255))
glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
g_draw = ImageDraw.Draw(glow)
for r in range(580, 0, -20):
    a = int(45 * (1.0 - r / 580.0))
    g_draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(215, 120, 60, a))
bg_base.alpha_composite(glow)

frames_dir = "/tmp/detras_bumper_frames_8s"
os.makedirs(frames_dir, exist_ok=True)

def ease_out_back(t, s_val=1.70158):
    t -= 1.0
    return t * t * ((s_val + 1.0) * t + s_val) + 1.0

def ease_in_out(t):
    return 0.5 * (1.0 - math.cos(math.pi * t))

# Ondas de sonido
wave_pulses = []

print(f"Renderizando {TOTAL_FRAMES} frames @ 60 FPS...")

for f in range(TOTAL_FRAMES):
    t_sec = f / FPS
    frame = bg_base.copy()

    # 1. Leve oscilación física del cartel inmobiliario
    sway_angle = 1.0 * math.sin(f * 0.06) * math.exp(-f * 0.005)
    if abs(sway_angle) > 0.05:
        cur_sign = sign_scaled.rotate(sway_angle, resample=Image.Resampling.BICUBIC, center=(int(195*s1024), int(135*s1024)), expand=True)
        cur_sign_x = sign_x - (cur_sign.width - sign_scaled.width) // 2
        cur_sign_y = sign_y - (cur_sign.height - sign_scaled.height) // 2
    else:
        cur_sign = sign_scaled
        cur_sign_x = sign_x
        cur_sign_y = sign_y

    # 2. Coreografía del Micrófono adaptada a los 8.8s:
    # 0.0s - 0.55s (f: 0-35): Escondido detrás del cartel ("Detrás...")
    # 0.55s - 1.20s (f: 35-72): Asoma con curiosidad por la derecha ("...de-trás...")
    # 1.20s - 2.60s (f: 72-156): ¡EXPLOSIÓN VOCAL "...DEL CARTEL!" Salto exultante al frente (3D)
    # 2.60s - 5.20s (f: 156-312): Groove musical, emite ondas concéntricas doradas
    # 5.20s - 6.60s (f: 312-396): Fusión del emblema completo y barrido destello brillante en letras
    # 6.60s - 7.50s (f: 396-450): Golpe de remate / crash de batería, aura de brillo dorado
    # 7.50s - 8.79s (f: 450-TOTAL): Fade suave y retención visual mientras apaga la reverberación natural

    if f < 35:
        mic_dx = -180
        mic_dy = 0
        mic_rot = -6.0
        mic_scale = 0.88
        mic_z_order = "behind"
    elif f < 72:
        # Asomándose
        p = (f - 35) / 37.0
        p_ease = ease_in_out(p)
        mic_dx = -180 + p_ease * 70.0 # se asoma hasta -110
        mic_dy = -p_ease * 18.0
        mic_rot = -6.0 - p_ease * 10.0 # inclina -16 deg con picardía
        mic_scale = 0.88 + p_ease * 0.04
        mic_z_order = "behind"
    elif f < 156:
        # ¡SALTO EXULTANTE en 'DEL CARTEL!'
        p = (f - 72) / 84.0
        p_overshoot = ease_out_back(p, s_val=1.9)
        mic_dx = -110.0 * (1.0 - p_overshoot)
        arc = math.sin(p * math.pi) * -48.0
        mic_dy = -18.0 * (1.0 - p) + arc
        mic_rot = math.sin(p * math.pi) * 16.0 * (1.0 - p * 0.4)
        mic_scale = 0.92 + 0.28 * math.sin(p * math.pi * 0.9)
        mic_z_order = "front"
    else:
        # Asentado en su lugar oficial
        mic_dx = 0
        mic_dy = 0
        mic_rot = 0
        mic_scale = 1.00
        mic_z_order = "front"

    # Ondas sonoras en los acentos de batería/bronces
    if f in [160, 205, 248, 290]:
        wave_pulses.append((f, rest_mic_x + mic_w // 2, rest_mic_y + int(mic_h * 0.35)))

    # Render mic
    cur_w = max(10, int(mic_w * mic_scale))
    cur_h = max(10, int(mic_h * mic_scale))
    cur_mic = mic_layer_orig.resize((cur_w, cur_h), Image.Resampling.LANCZOS)
    if abs(mic_rot) > 0.1:
        cur_mic = cur_mic.rotate(mic_rot, resample=Image.Resampling.BICUBIC, expand=True)

    cur_mic_x = int(rest_mic_x + mic_dx - (cur_mic.width - mic_w) // 2)
    cur_mic_y = int(rest_mic_y + mic_dy - (cur_mic.height - mic_h) // 2)

    # 3. Fusión del emblema oficial completo (fades in de f 300 a 360)
    emblem_alpha = 0.0
    if f >= 300:
        p_fuse = min(1.0, (f - 300) / 60.0)
        emblem_alpha = ease_in_out(p_fuse)

    # Capa de Mic Detrás
    if mic_z_order == "behind" and emblem_alpha < 0.99:
        frame.alpha_composite(cur_mic, (cur_mic_x, cur_mic_y))

    # Capa de Cartel
    if emblem_alpha < 0.99:
        frame.alpha_composite(cur_sign, (cur_sign_x, cur_sign_y))

    # Capa de Mic Delante
    if mic_z_order == "front" and emblem_alpha < 0.99:
        if 72 <= f <= 165:
            aura = Image.new("RGBA", (cur_mic.width + 40, cur_mic.height + 40), (0,0,0,0))
            a_draw = ImageDraw.Draw(aura)
            for ar in range(20, 0, -5):
                a_draw.ellipse([20-ar, 20-ar, cur_mic.width+20+ar, cur_mic.height+20+ar], fill=(255, 185, 90, int(18 * (1 - ar/20))))
            frame.alpha_composite(aura, (cur_mic_x - 20, cur_mic_y - 20))
        frame.alpha_composite(cur_mic, (cur_mic_x, cur_mic_y))

    # Render Emblema completo fusionado
    if emblem_alpha > 0.0:
        emb_arr = np.array(emblem_scaled)
        emb_arr[:, :, 3] = (emb_arr[:, :, 3] * emblem_alpha).astype(np.uint8)
        frame.alpha_composite(Image.fromarray(emb_arr), (emblem_x, emblem_y))

    # 4. Ondas sonoras activas
    for start_f, wx, wy in list(wave_pulses):
        age = f - start_f
        if 0 <= age <= 50:
            progress = age / 50.0
            r = int(20 + progress * 170)
            alpha = int(190 * (1.0 - progress))
            if alpha > 0:
                wave_overlay = Image.new("RGBA", (W, H), (0,0,0,0))
                w_draw = ImageDraw.Draw(wave_overlay)
                w_draw.ellipse([wx - r, wy - r, wx + r, wy + r], outline=(255, 210, 130, alpha), width=3)
                frame.alpha_composite(wave_overlay)

    # 5. Destello luminoso (Shimmer) sobre las letras de 'DETRÁS DEL CARTEL' (f: 350 a 410)
    if 350 <= f <= 410:
        p_shim = (f - 350) / 60.0
        shim_x = emblem_x + int(40 + p_shim * 650)
        shim_img = Image.new("RGBA", (W, H), (0,0,0,0))
        s_draw = ImageDraw.Draw(shim_img)
        for dx in range(-25, 26):
            s_alpha = int(85 * (1.0 - abs(dx)/25.0))
            x_top = shim_x + dx + 30
            x_bot = shim_x + dx - 30
            y_top = emblem_y + int(475 * s1024)
            y_bot = emblem_y + int(635 * s1024)
            s_draw.line([(x_top, y_top), (x_bot, y_bot)], fill=(255, 245, 210, s_alpha), width=2)
        frame.alpha_composite(shim_img)

    # 6. Flash / Bloom en el impacto final de batería (f: 405 a 435 ~ 6.75s a 7.25s)
    if 405 <= f <= 435:
        p_bloom = (f - 405) / 30.0
        bloom_alpha = int(90 * (1.0 - p_bloom))
        bloom = Image.new("RGBA", (W, H), (0,0,0,0))
        b_draw = ImageDraw.Draw(bloom)
        b_draw.ellipse([cx - 480, cy - 480, cx + 480, cy + 480], fill=(255, 225, 160, bloom_alpha))
        frame.alpha_composite(bloom)

    # 7. Escudo fijo al final: sin fade a negro (se mantiene sólido y nítido)
    pass

    # Guardar frame JPEG de altísima fidelidad
    frame.convert("RGB").save(f"{frames_dir}/frame_{f:04d}.jpg", quality=96)

    if f % 90 == 0 or f == TOTAL_FRAMES - 1:
        print(f"  Frame {f}/{TOTAL_FRAMES} ({f/TOTAL_FRAMES*100:.1f}%)")

render_dur = time.time() - start_time
print(f"Los {TOTAL_FRAMES} frames fueron renderizados en {render_dur:.2f} segundos!")

# Codificar con FFmpeg a MP4 con máxima calidad H.264 + AAC
print("Codificando video MP4 con FFmpeg...")
cmd_ffmpeg = [
    "/opt/homebrew/bin/ffmpeg", "-y",
    "-framerate", str(FPS),
    "-i", f"{frames_dir}/frame_%04d.jpg",
    "-i", AUDIO_CUT,
    "-c:v", "libx264",
    "-preset", "fast",
    "-crf", "17",
    "-pix_fmt", "yuv420p",
    "-c:a", "aac",
    "-b:a", "320k",
    "-shortest",
    FINAL_MP4_8S
]

res = subprocess.run(cmd_ffmpeg, capture_output=True, text=True)
if res.returncode == 0:
    print(f"¡EXITO! Video guardado en: {FINAL_MP4_8S}")
    # Copiar a las rutas requeridas
    import shutil
    shutil.copy2(FINAL_MP4_8S, FINAL_MP4_DEF)
    shutil.copy2(FINAL_MP4_8S, DOWNLOADS_MP4_8S)
    shutil.copy2(FINAL_MP4_8S, DOWNLOADS_MP4_DEF)
    print("Copiado exitosamente a Downloads y Grabación!")
else:
    print("Error FFmpeg:", res.stderr)
