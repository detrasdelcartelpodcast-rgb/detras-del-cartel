import os, sys, math, time, subprocess, shutil
from PIL import Image, ImageDraw, ImageFilter
import numpy as np

print("==================================================================")
print("🚀 RENDERIZANDO LAS 2 VERSIONES CON MICRÓFONO BAILARÍN Y DINÁMICO")
print("==================================================================")

# Rutas base
LOGO_DIR = "/Users/victormiascovsky/Antigravity/PROYECTOS_APPS/detras-del-cartel/src/assets/logos"
OUTPUT_DIR = "/Users/victormiascovsky/Library/Mobile Documents/com~apple~CloudDocs/Personales/Detras del cartel/Grabacion"
DOWNLOADS_DIR = "/Users/victormiascovsky/Downloads"
os.makedirs(OUTPUT_DIR, exist_ok=True)

# Cargar capas base
emblem_764 = Image.open(os.path.join(LOGO_DIR, "12-emblema-cobrizo-final-TRANSPARENTE-764.png")).convert("RGBA")
mic_layer_orig = Image.open(os.path.join(LOGO_DIR, "layer_mic.png")).convert("RGBA")
sign_layer_orig = Image.open(os.path.join(LOGO_DIR, "layer_sign_perfect2.png")).convert("RGBA")

# Dimensiones generales
W, H = 1920, 1080
cx, cy = W // 2, H // 2
FPS = 60

target_emblem_size = 750
emblem_scaled = emblem_764.resize((target_emblem_size, target_emblem_size), Image.Resampling.LANCZOS)
emblem_x = cx - target_emblem_size // 2
emblem_y = cy - target_emblem_size // 2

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

# Fondo oscuro de lujo con resplandor cálido
bg_base = Image.new("RGBA", (W, H), (7, 10, 17, 255))
glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
g_draw = ImageDraw.Draw(glow)
for r in range(580, 0, -20):
    a = int(45 * (1.0 - r / 580.0))
    g_draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(215, 120, 60, a))
bg_base.alpha_composite(glow)

def ease_out_back(t, s_val=1.70158):
    t -= 1.0
    return t * t * ((s_val + 1.0) * t + s_val) + 1.0

def ease_in_out(t):
    return 0.5 * (1.0 - math.cos(math.pi * t))

def ease_out_elastic(t):
    if t == 0: return 0.0
    if t == 1: return 1.0
    p = 0.3
    return math.pow(2, -10 * t) * math.sin((t - p / 4) * (2 * math.pi) / p) + 1.0

# =========================================================================
# FUNCIÓN DE RENDERIZADO GENERAL
# =========================================================================
def render_bumper(version_name, audio_path, duration_sec, is_full_20s=False, fade_to_black=False):
    t0 = time.time()
    total_frames = int(math.ceil(FPS * duration_sec))
    frames_dir = f"/tmp/frames_{version_name}"
    os.makedirs(frames_dir, exist_ok=True)
    
    print(f"\n--- Renderizando {version_name} ({duration_sec:.2f}s, {total_frames} frames @ 60 FPS) ---")
    
    wave_pulses = [] # (start_f, x, y)
    
    # BPM aprox de la canción = ~115 BPM -> ~31 frames por beat
    BEAT_FRAMES = 31.0
    
    for f in range(total_frames):
        t_sec = f / FPS
        frame = bg_base.copy()
        
        # 1. Movimiento del cartel (vaivén natural)
        sway_mag = 1.2 if is_full_20s else 1.0
        sway_angle = sway_mag * math.sin(f * 0.06) * math.exp(-f * 0.003)
        if abs(sway_angle) > 0.05:
            cur_sign = sign_scaled.rotate(sway_angle, resample=Image.Resampling.BICUBIC, center=(int(195*s1024), int(135*s1024)), expand=True)
            cur_sign_x = sign_x - (cur_sign.width - sign_scaled.width) // 2
            cur_sign_y = sign_y - (cur_sign.height - sign_scaled.height) // 2
        else:
            cur_sign = sign_scaled
            cur_sign_x = sign_x
            cur_sign_y = sign_y
            
        # Variables coreográficas del Micrófono
        mic_dx = 0
        mic_dy = 0
        mic_rot = 0.0
        mic_scale = 1.0
        mic_z_order = "behind"
        emblem_alpha = 0.0
        show_shimmer = False
        p_shim = 0.0
        show_bloom = False
        p_bloom = 0.0
        show_aura = False
        
        if not is_full_20s:
            # =================================================================
            # COREOGRAFÍA VERSIÓN 1 (8.8s - REMATE / CLÍMAX COMPLETO)
            # =================================================================
            # f 0..35 (0-0.58s): Asomando de espaldas, balanceándose rítmicamente
            # f 35..72 (0.58-1.20s): "¡De-trás..." Pasos de baile asomándose, rebota vertical
            # f 72..155 (1.20-2.58s): "...DEL CARTEL!" Salto acrobático exultante en parábola 3D
            # f 155..315 (2.58-5.25s): ¡BAILE RÍTMICO COMPLETO!
            #    - Bobbing vertical (rebote en Y de 14px sincronizado al beat)
            #    - Tilting lateral (inclinación de baile ±12° al ritmo)
            #    - Pulsos de escala (squash & stretch 0.95x a 1.08x)
            #    - Pasito adelante/atrás (vaivén en X de ±10px)
            # f 315..395 (5.25-6.58s): Fusión armónica del logotipo completo y destello
            # f 395..440 (6.58-7.33s): Remate de batería, bloom dorado
            # f 440..total: Retención triunfal y desvanecimiento
            
            if f < 35:
                # Oculto pero bailando detrás
                dance_bob = math.sin(f * 0.3) * 6.0
                mic_dx = -180 + math.cos(f * 0.2) * 5.0
                mic_dy = dance_bob
                mic_rot = -6.0 + math.sin(f * 0.25) * 4.0
                mic_scale = 0.88 + math.sin(f * 0.3) * 0.03
                mic_z_order = "behind"
            elif f < 72:
                # Asomándose bailando al beat de "¡De-trás..."
                p = (f - 35) / 37.0
                p_ease = ease_in_out(p)
                # Rebote de baile en Y mientras asoma
                dance_bounce = abs(math.sin(p * math.pi * 3)) * -14.0
                mic_dx = -180 + p_ease * 75.0 # asoma hasta -105
                mic_dy = -15.0 * p_ease + dance_bounce
                mic_rot = -6.0 - p_ease * 12.0 + math.sin(p * math.pi * 3) * 6.0
                mic_scale = 0.88 + p_ease * 0.05
                mic_z_order = "behind"
            elif f < 155:
                # ¡SALTO EXULTANTE en "...DEL CARTEL!"
                p = (f - 72) / 83.0
                p_overshoot = ease_out_back(p, s_val=2.0)
                mic_dx = -105.0 * (1.0 - p_overshoot)
                arc = math.sin(p * math.pi) * -52.0
                mic_dy = -15.0 * (1.0 - p) + arc
                mic_rot = math.sin(p * math.pi) * 18.0 * (1.0 - p * 0.35)
                mic_scale = 0.93 + 0.30 * math.sin(p * math.pi * 0.85)
                mic_z_order = "front"
                show_aura = True
            elif f < 315:
                # ¡EL MICRÓFONO BAILA CON PASOS DE BAILE EN EL GROOVE!
                mic_z_order = "front"
                p_dance = (f - 155) / BEAT_FRAMES
                # 1. Rebote en Y (bobbing elástico en cada beat)
                dance_y = abs(math.sin(p_dance * math.pi)) * -16.0
                # 2. Inclinación rítmica (sway tilt a los lados)
                dance_tilt = math.sin(p_dance * math.pi * 0.5) * 14.0
                # 3. Pequeño paso lateral (sway X)
                dance_x = math.cos(p_dance * math.pi * 0.5) * 12.0
                # 4. Respiración / pulso de escala (squash & stretch)
                dance_sc = 1.00 + math.sin(p_dance * math.pi) * 0.07
                
                # Desvanecer la intensidad del baile cuando se acerca la fusión
                damp = 1.0 if f < 275 else max(0.0, 1.0 - (f - 275) / 40.0)
                mic_dx = dance_x * damp
                mic_dy = dance_y * damp
                mic_rot = dance_tilt * damp
                mic_scale = 1.00 + (dance_sc - 1.00) * damp
                
                # Ondas sonoras en los beats fuertes
                if f in [165, 200, 235, 270]:
                    wave_pulses.append((f, rest_mic_x + mic_w // 2, rest_mic_y + int(mic_h * 0.35)))
            else:
                # Asentado en su posición oficial
                mic_dx = 0
                mic_dy = 0
                mic_rot = 0
                mic_scale = 1.0
                mic_z_order = "front"
                
            # Fusión del emblema
            if f >= 300:
                p_fuse = min(1.0, (f - 300) / 60.0)
                emblem_alpha = ease_in_out(p_fuse)
                
            # Destello letras (f: 350 a 410)
            if 350 <= f <= 410:
                show_shimmer = True
                p_shim = (f - 350) / 60.0
                
            # Bloom remate de batería (f: 405 a 435)
            if 405 <= f <= 435:
                show_bloom = True
                p_bloom = (f - 405) / 30.0
                
        else:
            # =================================================================
            # COREOGRAFÍA VERSIÓN 2 (20.47s - JINGLE COMPLETO ÍNTEGRO)
            # =================================================================
            # 0.0s - 3.8s (f 0..228): "Se va la duda, se va el temor..."
            #    Micrófono baila detrás del cartel, asomando por la derecha y luego arriba
            # 3.8s - 7.2s (f 228..432): "...queda el acto y por favor..."
            #    Micrófono sale a media distancia, baila pasitos a los lados
            # 7.2s - 11.68s (f 432..700): "...con Dani con Vic todo en su papel..."
            #    Baila alegremente en compás de 4 tiempos, se oculta y prepara el salto
            # 11.68s - 14.2s (f 700..852): "¡DETRÁS DEL CARTEL!"
            #    ¡SALTO EXULTANTE A PRIMER PLANO! Parábola aérea, giro 360 y aterrizaje
            # 14.2s - 17.5s (f 852..1050): Solo instrumental de vientos
            #    Micrófono baila exultante en primer plano con ondas sonoras
            # 17.5s - 19.5s (f 1050..1170): Fusión majestuosa del logotipo oficial y destello
            # 19.5s - 20.47s (f 1170..total): Remate, flash estelar y fade out
            
            p_beat = f / BEAT_FRAMES
            
            if f < 228:
                # Fase 1: Escondido, asomándose en ritmos alternados
                cycle = (f % 120) / 120.0
                peek_amount = math.sin(cycle * math.pi)
                mic_dx = -180 + peek_amount * 70.0 # asoma hasta -110
                mic_dy = math.sin(p_beat * math.pi) * -12.0
                mic_rot = -8.0 + math.sin(p_beat * math.pi * 0.5) * 10.0
                mic_scale = 0.88 + abs(math.sin(p_beat * math.pi)) * 0.05
                mic_z_order = "behind"
            elif f < 432:
                # Fase 2: Saliendo con pasos de baile a los costados
                p_mid = (f - 228) / (432 - 228)
                mic_z_order = "front" if p_mid > 0.4 else "behind"
                dance_hop = abs(math.sin(p_beat * math.pi)) * -18.0
                dance_side = math.sin(p_beat * math.pi * 0.5) * 25.0
                mic_dx = -110 + p_mid * 60.0 + dance_side
                mic_dy = -10.0 + dance_hop
                mic_rot = math.sin(p_beat * math.pi * 0.5) * 14.0
                mic_scale = 0.92 + math.sin(p_beat * math.pi) * 0.06
            elif f < 700:
                # Fase 3: "...con Dani con Vic todo en su papel..."
                # Baile coordinado junto al cartel
                mic_z_order = "front"
                dance_hop = abs(math.sin(p_beat * math.pi)) * -16.0
                dance_sway = math.cos(p_beat * math.pi * 0.5) * 16.0
                mic_dx = -50.0 + dance_sway
                mic_dy = dance_hop
                mic_rot = math.sin(p_beat * math.pi * 0.5) * 12.0
                mic_scale = 0.96 + math.sin(p_beat * math.pi) * 0.05
                if f in [460, 520, 580, 640]:
                    wave_pulses.append((f, rest_mic_x - 50 + mic_w // 2, rest_mic_y + int(mic_h * 0.35)))
            elif f < 852:
                # Fase 4: ¡GRAN SALTO EXULTANTE EN "¡DETRÁS DEL CARTEL!"!
                p = (f - 700) / 152.0
                p_overshoot = ease_out_back(p, s_val=2.2)
                mic_dx = -50.0 * (1.0 - p_overshoot)
                arc = math.sin(p * math.pi) * -65.0 # gran arco hacia arriba
                mic_dy = arc
                mic_rot = math.sin(p * math.pi * 2.0) * 20.0 * (1.0 - p * 0.5) # giro de baile
                mic_scale = 0.95 + 0.32 * math.sin(p * math.pi * 0.85)
                mic_z_order = "front"
                show_aura = True
            elif f < 1050:
                # Fase 5: Solo de vientos, el micrófono baila a pleno
                mic_z_order = "front"
                dance_hop = abs(math.sin(p_beat * math.pi)) * -20.0
                dance_side = math.sin(p_beat * math.pi * 0.5) * 15.0
                dance_tilt = math.sin(p_beat * math.pi * 0.5) * 15.0
                damp = 1.0 if f < 990 else max(0.0, 1.0 - (f - 990) / 60.0)
                mic_dx = dance_side * damp
                mic_dy = dance_hop * damp
                mic_rot = dance_tilt * damp
                mic_scale = 1.00 + (abs(math.sin(p_beat * math.pi)) * 0.08) * damp
                if f in [860, 900, 940, 980, 1020]:
                    wave_pulses.append((f, rest_mic_x + mic_w // 2, rest_mic_y + int(mic_h * 0.35)))
            else:
                # Fase 6: Emblema definitivo
                mic_dx = 0
                mic_dy = 0
                mic_rot = 0
                mic_scale = 1.0
                mic_z_order = "front"
                
            # Fusión de emblema (f: 1020 a 1090)
            if f >= 1020:
                p_fuse = min(1.0, (f - 1020) / 70.0)
                emblem_alpha = ease_in_out(p_fuse)
                
            # Shimmer en letras (f: 1080 a 1150)
            if 1080 <= f <= 1150:
                show_shimmer = True
                p_shim = (f - 1080) / 70.0
                
            # Bloom en el remate (f: 1150 a 1190)
            if 1150 <= f <= 1190:
                show_bloom = True
                p_bloom = (f - 1150) / 40.0
                
        # --- RENDERIZADO DE CAPAS ---
        # 1. Micrófono transformado
        cur_w = max(10, int(mic_w * mic_scale))
        cur_h = max(10, int(mic_h * mic_scale))
        cur_mic = mic_layer_orig.resize((cur_w, cur_h), Image.Resampling.LANCZOS)
        if abs(mic_rot) > 0.1:
            cur_mic = cur_mic.rotate(mic_rot, resample=Image.Resampling.BICUBIC, expand=True)
            
        cur_mic_x = int(rest_mic_x + mic_dx - (cur_mic.width - mic_w) // 2)
        cur_mic_y = int(rest_mic_y + mic_dy - (cur_mic.height - mic_h) // 2)
        
        # Detrás
        if mic_z_order == "behind" and emblem_alpha < 0.99:
            frame.alpha_composite(cur_mic, (cur_mic_x, cur_mic_y))
            
        # Cartel
        if emblem_alpha < 0.99:
            frame.alpha_composite(cur_sign, (cur_sign_x, cur_sign_y))
            
        # Delante
        if mic_z_order == "front" and emblem_alpha < 0.99:
            if show_aura:
                aura = Image.new("RGBA", (cur_mic.width + 40, cur_mic.height + 40), (0,0,0,0))
                a_draw = ImageDraw.Draw(aura)
                for ar in range(20, 0, -5):
                    a_draw.ellipse([20-ar, 20-ar, cur_mic.width+20+ar, cur_mic.height+20+ar], fill=(255, 185, 90, int(18 * (1 - ar/20))))
                frame.alpha_composite(aura, (cur_mic_x - 20, cur_mic_y - 20))
            frame.alpha_composite(cur_mic, (cur_mic_x, cur_mic_y))
            
        # Emblema oficial fusionado
        if emblem_alpha > 0.0:
            emb_arr = np.array(emblem_scaled)
            emb_arr[:, :, 3] = (emb_arr[:, :, 3] * emblem_alpha).astype(np.uint8)
            frame.alpha_composite(Image.fromarray(emb_arr), (emblem_x, emblem_y))
            
        # Ondas sonoras activas
        for start_f, wx, wy in list(wave_pulses):
            age = f - start_f
            if 0 <= age <= 50:
                prog = age / 50.0
                r = int(20 + prog * 175)
                alpha = int(190 * (1.0 - prog))
                if alpha > 0:
                    w_overlay = Image.new("RGBA", (W, H), (0,0,0,0))
                    w_draw = ImageDraw.Draw(w_overlay)
                    w_draw.ellipse([wx - r, wy - r, wx + r, wy + r], outline=(255, 210, 130, alpha), width=3)
                    frame.alpha_composite(w_overlay)
                    
        # Destello en letras (Shimmer)
        if show_shimmer:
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
            
        # Bloom remate
        if show_bloom:
            bloom_alpha = int(90 * (1.0 - p_bloom))
            bloom = Image.new("RGBA", (W, H), (0,0,0,0))
            b_draw = ImageDraw.Draw(bloom)
            b_draw.ellipse([cx - 480, cy - 480, cx + 480, cy + 480], fill=(255, 225, 160, bloom_alpha))
            frame.alpha_composite(bloom)
            
        # Fade a negro en últimos 15 frames (sólo si fade_to_black=True)
        if fade_to_black and f >= total_frames - 15:
            p_fade = (f - (total_frames - 15)) / 15.0
            fade_img = Image.new("RGBA", (W, H), (0, 0, 0, int(255 * p_fade)))
            frame.alpha_composite(fade_img)
            
        frame.convert("RGB").save(f"{frames_dir}/frame_{f:04d}.jpg", quality=96)
        
        if f % 120 == 0 or f == total_frames - 1:
            print(f"  Frame {f}/{total_frames} ({f/total_frames*100:.1f}%)")
            
    render_time = time.time() - t0
    print(f"Renderizado completado en {render_time:.2f} segundos. Codificando MP4...")
    
    mp4_out = f"/tmp/{version_name}.mp4"
    cmd_ffmpeg = [
        "/opt/homebrew/bin/ffmpeg", "-y",
        "-framerate", str(FPS),
        "-i", f"{frames_dir}/frame_%04d.jpg",
        "-i", audio_path,
        "-c:v", "libx264",
        "-preset", "fast",
        "-crf", "17",
        "-pix_fmt", "yuv420p",
        "-c:a", "aac",
        "-b:a", "320k",
        "-shortest",
        mp4_out
    ]
    subprocess.run(cmd_ffmpeg, check=True)
    return mp4_out

# =========================================================================
# EJECUCIÓN: VERSIÓN 1 (8.8s) y opcionalmente VERSIÓN 2 (20.5s)
# =========================================================================

# 1. Versión 1 (Remate 8.8s) - Escudo fijo al final, sin fade out
v1_mp4 = render_bumper("DetrasDelCartel_Bumper_Corte_8.8s", "/tmp/detras_v1_audio.wav", 8.793, is_full_20s=False, fade_to_black=False)

# Guardar V1 en Descargas y Grabación
shutil.copy2(v1_mp4, os.path.join(DOWNLOADS_DIR, "DetrasDelCartel_Bumper_Corte_8.8s.mp4"))
shutil.copy2(v1_mp4, os.path.join(DOWNLOADS_DIR, "DetrasDelCartel_Intro_Bumper_8s.mp4"))
shutil.copy2(v1_mp4, os.path.join(DOWNLOADS_DIR, "DetrasDelCartel_Intro_Bumper_7s.mp4"))
shutil.copy2(v1_mp4, os.path.join(OUTPUT_DIR, "DetrasDelCartel_Bumper_Corte_8.8s.mp4"))
shutil.copy2(v1_mp4, os.path.join(OUTPUT_DIR, "DetrasDelCartel_Intro_Bumper_7s.mp4"))
print("✅ Versión 1 (8.8s - Escudo fijo sin apagarse) guardada con éxito!")

if "--all" in sys.argv or "--v2" in sys.argv:
    # 2. Versión 2 (Completa 20.5s)
    v2_mp4 = render_bumper("DetrasDelCartel_Bumper_Completo_20s", "/tmp/detras_v2_audio.wav", 20.473, is_full_20s=True, fade_to_black=False)
    shutil.copy2(v2_mp4, os.path.join(DOWNLOADS_DIR, "DetrasDelCartel_Bumper_Completo_20s.mp4"))
    shutil.copy2(v2_mp4, os.path.join(OUTPUT_DIR, "DetrasDelCartel_Bumper_Completo_20s.mp4"))
    print("✅ Versión 2 (20.5s) guardada con éxito!")

print("\n🎉 RENDER TERMINADO EXITOSAMENTE!")
