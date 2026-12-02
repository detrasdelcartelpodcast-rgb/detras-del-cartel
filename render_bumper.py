import os, sys, math, time, subprocess
from PIL import Image, ImageDraw, ImageFilter
import numpy as np

print("Starting render_bumper.py...")
start_time = time.time()

# Paths
ASSETS_DIR = "/Users/victormiascovsky/Antigravity/PROYECTOS_APPS/detras-del-cartel/src/assets/logos"
JINGLES_DIR = "/Users/victormiascovsky/Library/Mobile Documents/com~apple~CloudDocs/Personales/Detras del cartel/Jingles"
OUTPUT_DIR = "/Users/victormiascovsky/Library/Mobile Documents/com~apple~CloudDocs/Personales/Detras del cartel/Grabacion"
os.makedirs(OUTPUT_DIR, exist_ok=True)

AUDIO_TRACK = os.path.join(JINGLES_DIR, "DetrasDelCartel_Track3_Opcion2_Remate_7s.mp3")
FINAL_MP4 = os.path.join(OUTPUT_DIR, "DetrasDelCartel_Intro_Bumper_7s.mp4")

# Load image assets
emblem_full = Image.open(os.path.join(ASSETS_DIR, "12-emblema-cobrizo-final-TRANSPARENTE-764.png")).convert("RGBA")
mic_orig = Image.open(os.path.join(ASSETS_DIR, "layer_mic.png")).convert("RGBA")
sign_orig = Image.open(os.path.join(ASSETS_DIR, "layer_sign_perfect2.png")).convert("RGBA")

# Setup constants
FPS = 60
DURATION_SEC = 7.0
TOTAL_FRAMES = int(FPS * DURATION_SEC) # 420 frames
W, H = 1920, 1080
cx, cy = W // 2, H // 2

# Scale constants
target_emblem_size = 720
emblem_scaled = emblem_full.resize((target_emblem_size, target_emblem_size), Image.Resampling.LANCZOS)
emblem_x = cx - target_emblem_size // 2
emblem_y = cy - target_emblem_size // 2

s1024 = target_emblem_size / 1024.0

# Base rest coordinates in 1920x1080 canvas
rest_mic_x = emblem_x + int(585 * s1024)
rest_mic_y = emblem_y + int(325 * s1024)
mic_w_base = int(mic_orig.width * s1024)
mic_h_base = int(mic_orig.height * s1024)

sign_w_base = int(sign_orig.width * s1024)
sign_h_base = int(sign_orig.height * s1024)
sign_scaled = sign_orig.resize((sign_w_base, sign_h_base), Image.Resampling.LANCZOS)
sign_x_base = emblem_x + int(85 * s1024)
sign_y_base = emblem_y + int(130 * s1024)

# Pre-render luxury background
bg_base = Image.new("RGBA", (W, H), (7, 11, 18, 255))
glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
g_draw = ImageDraw.Draw(glow)
for r in range(580, 0, -20):
    a = int(45 * (1.0 - r / 580.0))
    g_draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(215, 120, 60, a))
bg_base.alpha_composite(glow)

# Prepare frames dir
frames_dir = "/tmp/detras_bumper_frames"
os.makedirs(frames_dir, exist_ok=True)

# Helper easing curves
def ease_out_back(t, s=1.70158):
    t -= 1.0
    return t * t * ((s + 1.0) * t + s) + 1.0

def ease_in_out(t):
    return 0.5 * (1.0 - math.cos(math.pi * t))

def ease_out_cubic(t):
    return 1.0 - math.pow(1.0 - t, 3)

# Sound wave pulse tracker
wave_pulses = [] # tuples of (start_frame, center_x, center_y)

print(f"Rendering {TOTAL_FRAMES} frames @ 60 FPS...")

for f in range(TOTAL_FRAMES):
    t_sec = f / FPS
    frame = bg_base.copy()
    f_draw = ImageDraw.Draw(frame)

    # 1. Sign subtle physical sway
    sway_angle = 1.2 * math.sin(f * 0.08) * math.exp(-f * 0.008)
    if abs(sway_angle) > 0.05:
        cur_sign = sign_scaled.rotate(sway_angle, resample=Image.Resampling.BICUBIC, center=(int(195*s1024), int(135*s1024)), expand=True)
        cur_sign_x = sign_x_base - (cur_sign.width - sign_scaled.width) // 2
        cur_sign_y = sign_y_base - (cur_sign.height - sign_scaled.height) // 2
    else:
        cur_sign = sign_scaled
        cur_sign_x = sign_x_base
        cur_sign_y = sign_y_base

    # 2. Mic choreography
    # Phases:
    # f 0..30 (0.0-0.5s): Hidden behind sign
    # f 30..80 (0.5-1.33s): Peeks out from behind board
    # f 80..105 (1.33-1.75s): Hesitates/ducks back slightly
    # f 105..185 (1.75-3.08s): Exultant leap & pop forward to foreground!
    # f 185..280 (3.08-4.66s): At rest position, pulsing waves
    # f 280..365 (4.66-6.08s): Full emblem fades in, title banner shimmer
    # f 366..420 (6.08-7.00s): Final hit flash & ring-out hold

    mic_z_order = "behind" # behind or front of sign
    mic_scale = 0.90
    mic_rot = 0.0
    mic_alpha = 1.0

    if f < 30:
        # Fully hidden behind sign board
        mic_dx = -180
        mic_dy = 0
        mic_rot = -5.0
        mic_z_order = "behind"
    elif f < 80:
        # Peeking out to the right of board
        p = (f - 30) / 50.0
        p_ease = ease_in_out(p)
        mic_dx = -180 + p_ease * 65.0 # moves from -180 to -115
        mic_dy = -p_ease * 15.0
        mic_rot = -5.0 - p_ease * 8.0 # tilts -13 deg (peeking)
        mic_z_order = "behind"
    elif f < 105:
        # Hesitates / ducks back slightly ("escondiéndose")
        p = (f - 80) / 25.0
        p_ease = ease_in_out(p)
        mic_dx = -115 - p_ease * 25.0 # pulls back to -140
        mic_dy = -15.0 + p_ease * 5.0
        mic_rot = -13.0 + p_ease * 4.0
        mic_z_order = "behind"
    elif f < 185:
        # SALIDA EXULTANTE! Pops forward, jumps into foreground!
        p = (f - 105) / 80.0
        p_overshoot = ease_out_back(p, s=1.9)
        # Glides from -140 to 0
        mic_dx = -140.0 * (1.0 - p_overshoot)
        # Arcs upward in y then lands
        arc = math.sin(p * math.pi) * -45.0
        mic_dy = arc
        # Rotation swings from -9 to +12 to 0
        mic_rot = math.sin(p * math.pi) * 14.0 * (1.0 - p * 0.5)
        # Scale balloons up to 1.18x (exultant pop) then settles to 1.0
        mic_scale = 0.90 + 0.28 * math.sin(p * math.pi * 0.9)
        # Flip Z-order to FRONT once it begins jumping forward
        mic_z_order = "front"
    else:
        # Landed in official position
        mic_dx = 0
        mic_dy = 0
        mic_rot = 0
        mic_scale = 1.00
        mic_z_order = "front"

    # Spawn sound waves on musical beats
    if f in [190, 220, 250, 280]:
        wave_pulses.append((f, rest_mic_x + mic_w_base // 2, rest_mic_y + int(mic_h_base * 0.35)))

    # Compute actual mic render
    cur_w = max(10, int(mic_w_base * mic_scale))
    cur_h = max(10, int(mic_h_base * mic_scale))
    cur_mic = mic_orig.resize((cur_w, cur_h), Image.Resampling.LANCZOS)
    if abs(mic_rot) > 0.1:
        cur_mic = cur_mic.rotate(mic_rot, resample=Image.Resampling.BICUBIC, expand=True)

    cur_mic_x = int(rest_mic_x + mic_dx - (cur_mic.width - mic_w_base) // 2)
    cur_mic_y = int(rest_mic_y + mic_dy - (cur_mic.height - mic_h_base) // 2)

    # 3. Emblem fusion (starts fading in from frame 270 to 330)
    emblem_alpha = 0.0
    if f >= 270:
        p_fuse = min(1.0, (f - 270) / 50.0)
        emblem_alpha = ease_in_out(p_fuse)

    # Layer composition
    # If emblem is fading in, composite emblem first
    if emblem_alpha > 0.0:
        emb_arr = np.array(emblem_scaled)
        emb_arr[:, :, 3] = (emb_arr[:, :, 3] * emblem_alpha).astype(np.uint8)
        frame.alpha_composite(Image.fromarray(emb_arr), (emblem_x, emblem_y))

    # Render Behind Mic
    if mic_z_order == "behind" and emblem_alpha < 0.95:
        frame.alpha_composite(cur_mic, (cur_mic_x, cur_mic_y))

    # Render Sign
    if emblem_alpha < 0.95:
        frame.alpha_composite(cur_sign, (cur_sign_x, cur_sign_y))

    # Render Front Mic
    if mic_z_order == "front" and emblem_alpha < 0.95:
        # Add subtle warm aura when jumping exultantly
        if f >= 105 and f <= 195:
            aura = Image.new("RGBA", (cur_mic.width + 40, cur_mic.height + 40), (0,0,0,0))
            a_draw = ImageDraw.Draw(aura)
            for ar in range(20, 0, -5):
                a_draw.ellipse([20-ar, 20-ar, cur_mic.width+20+ar, cur_mic.height+20+ar], fill=(255, 185, 90, int(15 * (1 - ar/20))))
            frame.alpha_composite(aura, (cur_mic_x - 20, cur_mic_y - 20))
        frame.alpha_composite(cur_mic, (cur_mic_x, cur_mic_y))

    # 4. Render active sound waves
    for start_f, wx, wy in list(wave_pulses):
        age = f - start_f
        if 0 <= age <= 50:
            progress = age / 50.0
            r = int(25 + progress * 160)
            alpha = int(200 * (1.0 - progress))
            if alpha > 0:
                wave_overlay = Image.new("RGBA", (W, H), (0,0,0,0))
                w_draw = ImageDraw.Draw(wave_overlay)
                # 2px ring
                w_draw.ellipse([wx - r, wy - r, wx + r, wy + r], outline=(255, 205, 120, alpha), width=3)
                frame.alpha_composite(wave_overlay)

    # 5. Title Banner Shimmer / Specular Glint (f: 315 to 365)
    if 315 <= f <= 365:
        p_shim = (f - 315) / 50.0
        # Banner rect in canvas: y from emblem_y + 490 to emblem_y + 610
        # X sweeps from emblem_x + 50 to emblem_x + 670
        shim_x = emblem_x + int(50 + p_shim * 620)
        shim_img = Image.new("RGBA", (W, H), (0,0,0,0))
        s_draw = ImageDraw.Draw(shim_img)
        # Angled beam 45 degrees
        for dx in range(-30, 31):
            s_alpha = int(90 * (1.0 - abs(dx)/30.0))
            x_top = shim_x + dx + 30
            x_bot = shim_x + dx - 30
            y_top = emblem_y + int(480 * s1024)
            y_bot = emblem_y + int(630 * s1024)
            s_draw.line([(x_top, y_top), (x_bot, y_bot)], fill=(255, 245, 210, s_alpha), width=2)
        frame.alpha_composite(shim_img)

    # 6. Final Climax Flash on Remate (f: 366 to 385)
    if 366 <= f <= 385:
        p_flash = (f - 366) / 19.0
        flash_alpha = int(140 * (1.0 - p_flash))
        flash_img = Image.new("RGBA", (W, H), (0,0,0,0))
        fl_draw = ImageDraw.Draw(flash_img)
        fl_draw.ellipse([cx - 420, cy - 420, cx + 420, cy + 420], fill=(255, 220, 150, flash_alpha))
        frame.alpha_composite(flash_img)

    # 7. Final Hold / Dip (f: 415 to 420)
    if f >= 415:
        p_fade = (f - 415) / 5.0
        fade_img = Image.new("RGBA", (W, H), (0, 0, 0, int(255 * p_fade)))
        frame.alpha_composite(fade_img)

    # Save frame
    frame.convert("RGB").save(f"{frames_dir}/frame_{f:04d}.jpg", quality=95)

    if f % 60 == 0:
        print(f"  Rendered frame {f}/{TOTAL_FRAMES} ({f/TOTAL_FRAMES*100:.1f}%)")

render_dur = time.time() - start_time
print(f"All {TOTAL_FRAMES} frames rendered in {render_dur:.2f} seconds!")

# Encode with ffmpeg
print("Encoding MP4 video with ffmpeg...")
cmd_ffmpeg = [
    "/opt/homebrew/bin/ffmpeg", "-y",
    "-framerate", str(FPS),
    "-i", f"{frames_dir}/frame_%04d.jpg",
    "-i", AUDIO_TRACK,
    "-c:v", "libx264",
    "-preset", "fast",
    "-crf", "18",
    "-pix_fmt", "yuv420p",
    "-c:a", "aac",
    "-b:a", "320k",
    "-shortest",
    FINAL_MP4
]

res = subprocess.run(cmd_ffmpeg, capture_output=True, text=True)
if res.returncode == 0:
    print(f"SUCCESS! Output saved to: {FINAL_MP4}")
else:
    print("FFmpeg error:", res.stderr)

