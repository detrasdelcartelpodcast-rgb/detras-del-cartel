import os, sys, math, time, subprocess, shutil
from PIL import Image, ImageDraw, ImageFilter
import numpy as np

print("==================================================================")
print("🎷 RENDERIZANDO TRACK 1: BAILE LIGHT, CADENCIOSO Y ELEGANTE (107 BPM)")
print("==================================================================")

# Rutas base
LOGO_DIR = "/Users/victormiascovsky/Antigravity/PROYECTOS_APPS/detras-del-cartel/src/assets/logos"
OUTPUT_DIR = "/Users/victormiascovsky/Library/Mobile Documents/com~apple~CloudDocs/Personales/Detras del cartel/Grabacion"
DOWNLOADS_DIR = "/Users/victormiascovsky/Downloads"
os.makedirs(OUTPUT_DIR, exist_ok=True)

AUDIO_SOURCE = "/Users/victormiascovsky/Library/Mobile Documents/com~apple~CloudDocs/Personales/Detras del cartel/Jingles/DetrasDelCartel_2126_Track1.mp3"
AUDIO_SHORT = "/tmp/detras_track1_short_12_2s.wav"
AUDIO_FULL = "/tmp/detras_track1_full.wav"

# 1. Preparar audios exactos
if not os.path.exists(AUDIO_FULL):
    subprocess.run(["/opt/homebrew/bin/ffmpeg", "-y", "-i", AUDIO_SOURCE, "-ar", "48000", "-ac", "2", AUDIO_FULL], check=True)

# Corte exacto desde el inicio de 'DETRÁS DEL CARTEL' (15.75s) hasta el final (27.962s) = 12.212s
subprocess.run(["/opt/homebrew/bin/ffmpeg", "-y", "-ss", "15.75", "-to", "27.962", "-i", AUDIO_SOURCE, "-af", "afade=t=in:st=0:d=0.03", "-ar", "48000", "-ac", "2", AUDIO_SHORT], check=True)

# 2. Cargar capas de máxima calidad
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

# =========================================================================
# FUNCIÓN DE RENDERIZADO GENERAL PARA TRACK 1
# =========================================================================
def render_bumper_track1(version_name, audio_path, duration_sec, is_full=False):
    t0 = time.time()
    total_frames = int(math.ceil(FPS * duration_sec))
    frames_dir = f"/tmp/frames_{version_name}"
    os.makedirs(frames_dir, exist_ok=True)
    
    print(f"\n--- Renderizando {version_name} ({duration_sec:.2f}s, {total_frames} frames @ 60 FPS) ---")
    
    wave_pulses = [] # (start_f, x, y)
    
    # Tempo exacto Track 1 = ~107.14 BPM -> ~33.6 frames por beat
    BEAT_FRAMES = 33.6
    
    for f in range(total_frames):
        t_sec = f / FPS
        frame = bg_base.copy()
        
        # 1. Movimiento del cartel (vaivén natural suave y elegante)
        sway_mag = 0.9 if is_full else 0.8
        sway_angle = sway_mag * math.sin(f * 0.045) * math.exp(-f * 0.0015)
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
        
        if not is_full:
            # =================================================================
            # COREOGRAFÍA VERSIÓN CORTA (12.21s - INICIA EN 'DETRÁS DEL CARTEL')
            # =================================================================
            # f 0..20 (0-0.33s): Micro-respiración previa al canto
            # f 20..80 (0.33-1.33s): Suena "¡DE-TRÁS..."
            #    El micrófono asoma por detrás del cartel y balancea con picardía
            # f 80..160 (1.33-2.66s): Suena "...DEL CARTEL!"
            #    ¡GRAN SALTO ACROBÁTICO A PRIMER PLANO! Parábola aérea, giro y aterrizaje con aura
            # f 160..480 (2.66-8.00s): ¡EL BAILE LIGHT!
            #    - Bobbing elástico suave en Y de 9.5px (sincronizado a 107 BPM)
            #    - Inclinación sutil ±8°
            #    - Vaivén lateral suave ±7.5px
            #    - Pulsos de escala ligeros (1.035x)
            #    - Ondas sonoras doradas en los compases clave
            # f 470..550 (7.83-9.16s): Acomodo suave y fusión del emblema oficial
            # f 540..610 (9.00-10.16s): Shimmer / destello dorado en letras
            # f 610..660 (10.16-11.00s): Bloom en golpe de platillos/batería
            # f 660..total (11.00-12.21s): ESCUDO FIJO AL CIERRE (sin fade a negro)
            
            if f < 20:
                # Silencio / respiración previa
                mic_dx = -160
                mic_dy = 0
                mic_rot = -5.0
                mic_scale = 0.90
                mic_z_order = "behind"
            elif f < 80:
                # "¡DE-TRÁS..." - Asomándose bailando al compás
                p = (f - 20) / 60.0
                p_ease = ease_in_out(p)
                dance_bounce = abs(math.sin(p * math.pi * 2)) * -10.0
                mic_dx = -160 + p_ease * 60.0
                mic_dy = -10.0 * p_ease + dance_bounce
                mic_rot = -5.0 - p_ease * 8.0 + math.sin(p * math.pi * 2) * 4.0
                mic_scale = 0.90 + p_ease * 0.04
                mic_z_order = "behind"
            elif f < 160:
                # "...DEL CARTEL!" - Salto acrobático exultante hacia adelante
                p = (f - 80) / 80.0
                p_ease = ease_out_back(p, s_val=1.8)
                mic_dx = -100.0 * (1.0 - p_ease)
                arc = math.sin(p * math.pi) * -50.0
                mic_dy = -10.0 * (1.0 - p) + arc
                mic_rot = math.sin(p * math.pi) * 16.0 * (1.0 - p * 0.3)
                mic_scale = 0.94 + 0.25 * math.sin(p * math.pi * 0.85)
                mic_z_order = "front"
                show_aura = True
            elif f < 480:
                # BAILE LIGHT ELEGANTE A 107 BPM
                mic_z_order = "front"
                p_dance = (f - 160) / BEAT_FRAMES
                # 1. Rebote suave en Y
                dance_y = abs(math.sin(p_dance * math.pi)) * -9.5
                # 2. Inclinación cadenciosa
                dance_tilt = math.sin(p_dance * math.pi * 0.5) * 8.0
                # 3. Paso lateral fino
                dance_x = math.cos(p_dance * math.pi * 0.5) * 7.5
                # 4. Respiración / escala delicada
                dance_sc = 1.00 + math.sin(p_dance * math.pi) * 0.035
                
                # Desvanecer sutilmente el baile al acercarse la fusión
                damp = 1.0 if f < 430 else max(0.0, 1.0 - (f - 430) / 50.0)
                mic_dx = dance_x * damp
                mic_dy = dance_y * damp
                mic_rot = dance_tilt * damp
                mic_scale = 1.00 + (dance_sc - 1.00) * damp
                
                # Ondas sonoras doradas en los compases clave
                if f in [170, 204, 238, 272, 306, 340, 374, 408, 442]:
                    wave_pulses.append((f, rest_mic_x + mic_w // 2, rest_mic_y + int(mic_h * 0.35)))
            else:
                # Asentado en su posición oficial
                mic_dx = 0
                mic_dy = 0
                mic_rot = 0
                mic_scale = 1.0
                mic_z_order = "front"
                
            # Fusión del emblema oficial
            if f >= 470:
                p_fuse = min(1.0, (f - 470) / 80.0)
                emblem_alpha = ease_in_out(p_fuse)
                
            # Destello en letras (f: 540 a 610)
            if 540 <= f <= 610:
                show_shimmer = True
                p_shim = (f - 540) / 70.0
                
            # Bloom remate final de batería (f: 610 a 660)
            if 610 <= f <= 660:
                show_bloom = True
                p_bloom = (f - 610) / 50.0
                
        else:
            # =================================================================
            # COREOGRAFÍA VERSIÓN COMPLETA (27.96s - TRACK 1 COMPLETO ÍNTEGRO)
            # =================================================================
            # 0.0s - 6.0s (f 0..360): Intro vocal suave ("Se va la duda, se va el temor...")
            #    Micrófono baila detrás del cartel con balanceo suave
            # 6.0s - 10.0s (f 360..600): "...queda el acto..."
            #    Micrófono asoma a la derecha, baila pasitos calmos
            # 10.0s - 11.5s (f 600..690): Entran los bronces y batería a 107 BPM
            #    Salto elegante a primer plano
            # 11.5s - 16.5s (f 690..990): "con Dani con Vic todo en su papel..."
            #    Baile light rítmico en primer plano
            # 16.5s - 18.3s (f 990..1100): Clímax de la frase ("¡DETRÁS DEL CARTEL!")
            #    Salto acrobático exultante y giro 360
            # 18.3s - 24.3s (f 1100..1460): Outro groove instrumental
            #    Baile light cadencioso a 107 BPM con ondas sonoras
            # 24.3s - 26.5s (f 1460..1590): Fusión del emblema y destello en letras
            # 26.5s - 27.96s (f 1590..total): Remate final, bloom y escudo fijo
            
            p_beat = f / BEAT_FRAMES
            
            if f < 360:
                # Oculto detrás, balanceo cadencioso
                sway_side = math.sin(p_beat * math.pi * 0.5) * 12.0
                sway_up = math.cos(p_beat * math.pi) * 6.0
                mic_dx = -180 + sway_side
                mic_dy = sway_up
                mic_rot = -8.0 + math.sin(p_beat * math.pi * 0.5) * 5.0
                mic_scale = 0.88 + math.sin(p_beat * math.pi) * 0.02
                mic_z_order = "behind"
            elif f < 600:
                # Asomándose por el lateral con baile suave
                p_trans = min(1.0, (f - 360) / 60.0)
                sway_side = math.sin(p_beat * math.pi * 0.5) * 15.0
                sway_up = abs(math.sin(p_beat * math.pi)) * -10.0
                mic_dx = -180 + p_trans * 70.0 + sway_side
                mic_dy = -15.0 * p_trans + sway_up
                mic_rot = -12.0 + math.sin(p_beat * math.pi * 0.5) * 7.0
                mic_scale = 0.90 + math.sin(p_beat * math.pi) * 0.03
                mic_z_order = "behind"
            elif f < 690:
                # Salto suave hacia adelante en la entrada de la batería
                p = (f - 600) / 90.0
                p_ease = ease_out_back(p, s_val=1.5)
                mic_dx = -110.0 * (1.0 - p_ease)
                arc = math.sin(p * math.pi) * -45.0
                mic_dy = -15.0 * (1.0 - p) + arc
                mic_rot = math.sin(p * math.pi) * 15.0
                mic_scale = 0.92 + 0.22 * math.sin(p * math.pi * 0.85)
                mic_z_order = "front"
                show_aura = True
            elif f < 990:
                # BAILE LIGHT EN PRIMER PLANO
                mic_z_order = "front"
                p_dance = (f - 690) / BEAT_FRAMES
                mic_dy = abs(math.sin(p_dance * math.pi)) * -9.5
                mic_rot = math.sin(p_dance * math.pi * 0.5) * 8.5
                mic_dx = math.cos(p_dance * math.pi * 0.5) * 8.0
                mic_scale = 1.00 + math.sin(p_dance * math.pi) * 0.035
                if f % int(BEAT_FRAMES * 2) == 0:
                    wave_pulses.append((f, rest_mic_x + mic_w // 2, rest_mic_y + int(mic_h * 0.35)))
            elif f < 1100:
                # ¡GRAN SALTO EN EL CLÍMAX '¡DETRÁS DEL CARTEL!'!
                p = (f - 990) / 110.0
                p_ease = ease_out_back(p, s_val=1.8)
                mic_z_order = "front"
                show_aura = True
                arc = math.sin(p * math.pi) * -55.0
                mic_dx = math.sin(p * math.pi * 2) * 20.0
                mic_dy = arc
                mic_rot = p * 360.0
                mic_scale = 1.00 + 0.25 * math.sin(p * math.pi)
            elif f < 1460:
                # BAILE LIGHT CONTINUO EN EL OUTRO INSTRUMENTAL
                mic_z_order = "front"
                p_dance = (f - 1100) / BEAT_FRAMES
                mic_dy = abs(math.sin(p_dance * math.pi)) * -9.0
                mic_rot = math.sin(p_dance * math.pi * 0.5) * 7.5
                mic_dx = math.cos(p_dance * math.pi * 0.5) * 7.0
                mic_scale = 1.00 + math.sin(p_dance * math.pi) * 0.03
                
                # Desvanecer movimiento antes de la fusión
                damp = 1.0 if f < 1400 else max(0.0, 1.0 - (f - 1400) / 60.0)
                mic_dx *= damp
                mic_dy *= damp
                mic_rot *= damp
                mic_scale = 1.00 + (mic_scale - 1.00) * damp
                
                if f % int(BEAT_FRAMES * 2) == 0 and f < 1400:
                    wave_pulses.append((f, rest_mic_x + mic_w // 2, rest_mic_y + int(mic_h * 0.35)))
            else:
                # Asentado en su posición oficial
                mic_dx = 0
                mic_dy = 0
                mic_rot = 0
                mic_scale = 1.0
                mic_z_order = "front"
                
            # Fusión del emblema oficial (f: 1460 a 1550)
            if f >= 1460:
                p_fuse = min(1.0, (f - 1460) / 90.0)
                emblem_alpha = ease_in_out(p_fuse)
                
            # Shimmer en letras (f: 1530 a 1600)
            if 1530 <= f <= 1600:
                show_shimmer = True
                p_shim = (f - 1530) / 70.0
                
            # Bloom remate final de metales/batería (f: 1590 a 1645)
            if 1590 <= f <= 1645:
                show_bloom = True
                p_bloom = (f - 1590) / 55.0
                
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
            
        # ¡ESCUDO FIJO AL FINAL: SIN FADE OUT!
        # El escudo permanece 100% visible, brillante y sólido hasta el último frame.
        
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
# EJECUCIÓN: AMBAS VERSIONES DE TRACK 1
# =========================================================================

# 1. Versión Corta (12.2s - Inicia diciendo 'DETRÁS DEL CARTEL' con remate completo)
v1_mp4 = render_bumper_track1("DetrasDelCartel_Track1_Bumper_Corte_12s", AUDIO_SHORT, 12.212, is_full=False)

# Guardar versión corta
shutil.copy2(v1_mp4, os.path.join(DOWNLOADS_DIR, "DetrasDelCartel_Track1_Bumper_Corte_12s.mp4"))
shutil.copy2(v1_mp4, os.path.join(DOWNLOADS_DIR, "DetrasDelCartel_Track1_Intro_Bumper_12s.mp4"))
shutil.copy2(v1_mp4, os.path.join(DOWNLOADS_DIR, "DetrasDelCartel_Track1_Intro_Bumper_9s.mp4"))
shutil.copy2(v1_mp4, os.path.join(DOWNLOADS_DIR, "DetrasDelCartel_Track1_Bumper_Corte_9.7s.mp4"))
shutil.copy2(v1_mp4, os.path.join(OUTPUT_DIR, "DetrasDelCartel_Track1_Bumper_Corte_12s.mp4"))
shutil.copy2(v1_mp4, os.path.join(OUTPUT_DIR, "DetrasDelCartel_Track1_Intro_Bumper_12s.mp4"))
shutil.copy2(v1_mp4, os.path.join(OUTPUT_DIR, "DetrasDelCartel_Track1_Intro_Bumper_9s.mp4"))
shutil.copy2(v1_mp4, os.path.join(OUTPUT_DIR, "DetrasDelCartel_Track1_Bumper_Corte_9.7s.mp4"))
print("✅ Versión Corta (12.2s - Iniciando con 'DETRÁS DEL CARTEL') guardada con éxito!")

if "--all" in sys.argv:
    # 2. Versión Larga Completa (27.96s - Canción completa Track 1)
    v2_mp4 = render_bumper_track1("DetrasDelCartel_Track1_Bumper_Completo_28s", AUDIO_FULL, 27.962, is_full=True)
    shutil.copy2(v2_mp4, os.path.join(DOWNLOADS_DIR, "DetrasDelCartel_Track1_Bumper_Completo_28s.mp4"))
    shutil.copy2(v2_mp4, os.path.join(OUTPUT_DIR, "DetrasDelCartel_Track1_Bumper_Completo_28s.mp4"))
    print("✅ Versión Completa (28s) guardada con éxito!")

print("\n🎉 RENDER DE TRACK 1 FINALIZADO CON ÉXITO!")
