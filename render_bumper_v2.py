import os, math, time, subprocess
from PIL import Image, ImageDraw, ImageFilter
import numpy as np

print("Starting render_bumper_v2.py...")
start_time = time.time()

# 1. Prepare exact Audio Cut from DetrasDelCartel_2126_Track3.mp3
# Exactly from right after 'papel' (12.85s) to the end (20.473s)
AUDIO_SOURCE = "/Users/victormiascovsky/Library/Mobile Documents/com~apple~CloudDocs/Personales/Detras del cartel/Jingles/DetrasDelCartel_2126_Track3.mp3"
AUDIO_CUT = "/tmp/detras_track3_vocal_final.wav"

cmd_audio = [
    "/opt/homebrew/bin/ffmpeg", "-y",
    "-ss", "12.85",
    "-to", "20.473",
    "-i", AUDIO_SOURCE,
    "-af", "afade=t=in:st=0:d=0.05",
    "-ar", "48000",
    "-ac", "2",
    AUDIO_CUT
]
subprocess.run(cmd_audio, check=True)

# Probe duration of the audio cut
cmd_probe = ["/opt/homebrew/bin/ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", AUDIO_CUT]
dur_str = subprocess.check_output(cmd_probe, text=True).strip()
AUDIO_DURATION = float(dur_str)
print(f"Exact Audio Cut duration: {AUDIO_DURATION:.3f} seconds")

# 2. Setup Video Dimensions and Framerate
FPS = 60
TOTAL_FRAMES = int(math.ceil(FPS * AUDIO_DURATION)) # ~457 frames
W, H = 1920, 1080
cx, cy = W // 2, H // 2

OUTPUT_DIR = "/Users/victormiascovsky/Library/Mobile Documents/com~apple~CloudDocs/Personales/Detras del cartel/Grabacion"
FINAL_MP4 = os.path.join(OUTPUT_DIR, "DetrasDelCartel_Intro_Bumper_7s.mp4")
DOWNLOADS_MP4 = "/Users/victormiascovsky/Downloads/DetrasDelCartel_Intro_Bumper_7s.mp4"
DOWNLOADS_MP3 = "/Users/victormiascovsky/Downloads/DetrasDelCartel_Track3_Final_DetrasDelCartel.mp3"

# Copy audio to Downloads
subprocess.run(["/opt/homebrew/bin/ffmpeg", "-y", "-i", AUDIO_CUT, "-c:a", "libmp3lame", "-b:a", "320k", DOWNLOADS_MP3], check=True)

# 3. Load & Prepare Layers from 12-emblema-cobrizo-final-TRANSPARENTE-764.png
# This ensures 100% ZERO alignment mismatch!
LOGO_BASE = "/Users/victormiascovsky/Antigravity/PROYECTOS_APPS/detras-del-cartel/src/assets/logos/12-emblema-cobrizo-final-TRANSPARENTE-764.png"
emblem_764 = Image.open(LOGO_BASE).convert("RGBA")

# Target scale: emblem size on canvas = 750px
target_emblem_size = 750
s = target_emblem_size / 764.0
emblem_scaled = emblem_764.resize((target_emblem_size, target_emblem_size), Image.Resampling.LANCZOS)
emblem_x = cx - target_emblem_size // 2
emblem_y = cy - target_emblem_size // 2

# Cutout Microphone and Sign directly from emblem_scaled in canvas coordinates
# In emblem_scaled (750x750):
# Find bounding boxes:
arr_emb = np.array(emblem_scaled)
# The mic is on the right: x roughly 420..610, y roughly 230..520
# Let's crop mic mask
mic_x1 = int(430 * s)
mic_y1 = int(240 * s)
mic_x2 = int(600 * s)
mic_y2 = int(520 * s)

# Using our pre-extracted pristine layers scaled to match:
mic_layer_orig = Image.open("/Users/victormiascovsky/Antigravity/PROYECTOS_APPS/detras-del-cartel/src/assets/logos/layer_mic.png").convert("RGBA")
sign_layer_orig = Image.open("/Users/victormiascovsky/Antigravity/PROYECTOS_APPS/detras-del-cartel/src/assets/logos/layer_sign_perfect2.png").convert("RGBA")

# The 1024 to 750 ratio:
s1024 = target_emblem_size / 1024.0
mic_w = int(mic_layer_orig.width * s1024)
mic_h = int(mic_layer_orig.height * s1024)
mic_scaled = mic_layer_orig.resize((mic_w, mic_h), Image.Resampling.LANCZOS)

sign_w = int(sign_layer_orig.width * s1024)
sign_h = int(sign_layer_orig.height * s1024)
sign_scaled = sign_layer_orig.resize((sign_w, sign_h), Image.Resampling.LANCZOS)

# Coordinates relative to canvas
rest_mic_x = emblem_x + int(585 * s1024)
rest_mic_y = emblem_y + int(325 * s1024)
sign_x = emblem_x + int(85 * s1024)
sign_y = emblem_y + int(130 * s1024)

# Create background
bg_base = Image.new("RGBA", (W, H), (7, 10, 17, 255))
glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
g_draw = ImageDraw.Draw(glow)
for r in range(580, 0, -20):
    a = int(45 * (1.0 - r / 580.0))
    g_draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(215, 120, 60, a))
bg_base.alpha_composite(glow)

frames_dir = "/tmp/detras_bumper_frames_v2"
os.makedirs(frames_dir, exist_ok=True)

def ease_out_back(t, s_val=1.70158):
    t -= 1.0
    return t * t * ((s_val + 1.0) * t + s_val) + 1.0

def ease_in_out(t):
    return 0.5 * (1.0 - math.cos(math.pi * t))

# Timeline events synchronized with audio (starting at 12.85s of Track 3):
# Audio cues:
# 0.0s - 0.4s (f: 0-25): Quick breath / attack onset
# 0.4s - 1.2s (f: 25-75): Vocal begins '¡De-trás...' -> Mic peeks out from behind board
# 1.2s - 2.5s (f: 75-150): Vocal hits '...del CAR-TEL!' -> Mic leaps exultantly forward in arc!
# 2.5s - 4.5s (f: 150-270): Horns/Groove rocks -> Mic pulses soundwaves
# 4.5s - 6.0s (f: 270-360): Full emblem locks in, golden title shine sweeps across letters
# 6.0s - 7.62s (f: 360-457): Final Drum Impact & crash at ~6.7s, golden bloom & natural reverb ring-out!

wave_pulses = []

print(f"Rendering {TOTAL_FRAMES} frames @ 60 FPS...")

for f in range(TOTAL_FRAMES):
    t_sec = f / FPS
    frame = bg_base.copy()

    # 1. Sign subtle physical sway
    sway_angle = 1.0 * math.sin(f * 0.07) * math.exp(-f * 0.007)
    if abs(sway_angle) > 0.05:
        cur_sign = sign_scaled.rotate(sway_angle, resample=Image.Resampling.BICUBIC, center=(int(195*s1024), int(135*s1024)), expand=True)
        cur_sign_x = sign_x - (cur_sign.width - sign_scaled.width) // 2
        cur_sign_y = sign_y - (cur_sign.height - sign_scaled.height) // 2
    else:
        cur_sign = sign_scaled
        cur_sign_x = sign_x
        cur_sign_y = sign_y

    # 2. Mic choreography
    if f < 25:
        # Hidden behind sign board
        mic_dx = -180
        mic_dy = 0
        mic_rot = -6.0
        mic_scale = 0.88
        mic_z_order = "behind"
    elif f < 75:
        # '¡De-trás...' Peeks out from behind sign!
        p = (f - 25) / 50.0
        p_ease = ease_in_out(p)
        mic_dx = -180 + p_ease * 70.0 # moves from -180 to -110 (head visible!)
        mic_dy = -p_ease * 18.0
        mic_rot = -6.0 - p_ease * 10.0 # tilts -16 deg (curious peek!)
        mic_scale = 0.88 + p_ease * 0.04
        mic_z_order = "behind"
    elif f < 155:
        # '...del CAR-TEL!' SALIDA EXULTANTE! Pops forward to foreground!
        p = (f - 75) / 80.0
        p_overshoot = ease_out_back(p, s_val=1.9)
        mic_dx = -110.0 * (1.0 - p_overshoot)
        # Arching leap
        arc = math.sin(p * math.pi) * -45.0
        mic_dy = -18.0 * (1.0 - p) + arc
        # Rotation swings proudly
        mic_rot = math.sin(p * math.pi) * 16.0 * (1.0 - p * 0.4)
        # Scale balloons to 1.20x (exultant chest puff) then settles
        mic_scale = 0.92 + 0.28 * math.sin(p * math.pi * 0.9)
        mic_z_order = "front"
    else:
        # Landed in official position
        mic_dx = 0
        mic_dy = 0
        mic_rot = 0
        mic_scale = 1.00
        mic_z_order = "front"

    # Sound wave pulses on musical accents
    if f in [160, 195, 230, 265]:
        wave_pulses.append((f, rest_mic_x + mic_w // 2, rest_mic_y + int(mic_h * 0.35)))

    # Compute mic image
    cur_w = max(10, int(mic_w * mic_scale))
    cur_h = max(10, int(mic_h * mic_scale))
    cur_mic = mic_layer_orig.resize((cur_w, cur_h), Image.Resampling.LANCZOS)
    if abs(mic_rot) > 0.1:
        cur_mic = cur_mic.rotate(mic_rot, resample=Image.Resampling.BICUBIC, expand=True)

    cur_mic_x = int(rest_mic_x + mic_dx - (cur_mic.width - mic_w) // 2)
    cur_mic_y = int(rest_mic_y + mic_dy - (cur_mic.height - mic_h) // 2)

    # 3. Emblem fusion (fades in cleanly from f 260 to 320)
    emblem_alpha = 0.0
    if f >= 260:
        p_fuse = min(1.0, (f - 260) / 60.0)
        emblem_alpha = ease_in_out(p_fuse)

    # Render Behind Mic
    if mic_z_order == "behind" and emblem_alpha < 0.99:
        frame.alpha_composite(cur_mic, (cur_mic_x, cur_mic_y))

    # Render Sign
    if emblem_alpha < 0.99:
        frame.alpha_composite(cur_sign, (cur_sign_x, cur_sign_y))

    # Render Front Mic
    if mic_z_order == "front" and emblem_alpha < 0.99:
        # Golden aura during exultant leap
        if 75 <= f <= 165:
            aura = Image.new("RGBA", (cur_mic.width + 40, cur_mic.height + 40), (0,0,0,0))
            a_draw = ImageDraw.Draw(aura)
            for ar in range(20, 0, -5):
                a_draw.ellipse([20-ar, 20-ar, cur_mic.width+20+ar, cur_mic.height+20+ar], fill=(255, 185, 90, int(18 * (1 - ar/20))))
            frame.alpha_composite(aura, (cur_mic_x - 20, cur_mic_y - 20))
        frame.alpha_composite(cur_mic, (cur_mic_x, cur_mic_y))

    # Render Full Emblem when fading in
    if emblem_alpha > 0.0:
        emb_arr = np.array(emblem_scaled)
        emb_arr[:, :, 3] = (emb_arr[:, :, 3] * emblem_alpha).astype(np.uint8)
        frame.alpha_composite(Image.fromarray(emb_arr), (emblem_x, emblem_y))

    # 4. Render active sound waves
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

    # 5. Title Banner Shimmer (f: 305 to 360)
    if 305 <= f <= 360:
        p_shim = (f - 305) / 55.0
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

    # 6. Final Cymbal / Drum Impact Bloom (f: 400 to 425) - aligned with the song crash
    if 400 <= f <= 425:
        p_bloom = (f - 400) / 25.0
        bloom_alpha = int(90 * (1.0 - p_bloom))
        bloom = Image.new("RGBA", (W, H), (0,0,0,0))
        b_draw = ImageDraw.Draw(bloom)
        for br in range(400, 0, -40):
            ba = int(bloom_alpha * (1.0 - br/400.0))
            b_draw.ellipse([cx - br, cy - br, cx + br, cy + br], fill=(255, 215, 140, ba))
        frame.alpha_composite(bloom)

    # 7. Natural Hold till end of track (f: 450 to 457 subtle dip)
    if f >= 450:
        p_fade = (f - 450) / 7.0
        fade_img = Image.new("RGBA", (W, H), (0, 0, 0, int(220 * p_fade)))
        frame.alpha_composite(fade_img)

    # Save frame
    frame.convert("RGB").save(f"{frames_dir}/frame_{f:04d}.jpg", quality=95)

    if f % 90 == 0:
        print(f"  Rendered frame {f}/{TOTAL_FRAMES} ({f/TOTAL_FRAMES*100:.1f}%)")

render_dur = time.time() - start_time
print(f"All {TOTAL_FRAMES} frames rendered in {render_dur:.2f} seconds!")

# 4. Encode MP4 with exact audio
print("Encoding final MP4 with ffmpeg...")
cmd_ffmpeg = [
    "/opt/homebrew/bin/ffmpeg", "-y",
    "-framerate", str(FPS),
    "-i", f"{frames_dir}/frame_%04d.jpg",
    "-i", AUDIO_CUT,
    "-c:v", "libx264",
    "-preset", "fast",
    "-crf", "18",
    "-pix_fmt", "yuv420p",
    "-c:a", "aac",
    "-b:a", "320k",
    "-shortest",
    FINAL_MP4
]
subprocess.run(cmd_ffmpeg, check=True)

# Copy to Downloads
subprocess.run(["cp", FINAL_MP4, DOWNLOADS_MP4], check=True)
print(f"SUCCESS! Output saved to:\n  {FINAL_MP4}\n  {DOWNLOADS_MP4}")

