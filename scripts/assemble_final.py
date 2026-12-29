#!/usr/bin/env python3
"""Assemble 5 rendered Blender acts into 1080x1920 final.mp4 (with SFX audio & captions) + side-by-side compare.mp4."""
import math
import os
import random
import struct
import subprocess
import wave

BASE = "/workspace/engine-research/clone"
FRAMES_DIR = f"{BASE}/renders/final_frames"
REF_MP4 = f"{BASE}/ref/RmxkjitYDWY_hd.mp4"
FINAL_MP4 = f"{BASE}/final.mp4"
COMPARE_MP4 = f"{BASE}/compare.mp4"
AUDIO_WAV = f"{BASE}/renders/sfx_track.wav"
WORK = f"{BASE}/renders/assemble_tmp"
os.makedirs(WORK, exist_ok=True)

# 5 acts x 4.0s each = 20.0s total (20 frames @ 5fps -> minterpolate 30fps = super smooth 4s per act)
ACTS = [
    ("act1_hangar",    "SIX INFANTRY BAZOOKAS",  0.0),   # ref timestamp 0.0s
    ("act2_captain",   "BURST OUT LAUGHING",    11.5),   # ref timestamp 11.5s
    ("act3_flight",    "TREETOP HEIGHT",        28.0),   # ref timestamp 28.0s
    ("act4_explosion", "BOOM! DIRECT HIT",      39.0),   # ref timestamp 39.0s
    ("act5_diagram",   "THIN TOP ARMOR",        51.0),   # ref timestamp 51.0s
]
ACT_DUR = 4.0
SR = 44100


def generate_sfx_wav(path):
    """Synthesize a punchy 20.0s synchronized SFX track matching all 5 acts."""
    total_samples = int(len(ACTS) * ACT_DUR * SR)
    rng = random.Random(1337)
    samples = [0.0] * total_samples

    for i in range(total_samples):
        t = i / SR
        act = int(t // ACT_DUR)
        lt = t - act * ACT_DUR
        val = 0.0

        if act == 0:
            # Hangar warm room hum + metallic wrench clinks at 1.2s and 2.6s
            val += 0.06 * math.sin(2 * math.pi * 65 * t) + 0.02 * rng.uniform(-1, 1)
            for ct in (1.2, 2.6):
                if ct <= lt < ct + 0.25:
                    dt = lt - ct
                    env = math.exp(-dt * 18.0)
                    val += 0.35 * env * (math.sin(2 * math.pi * 1420 * dt) + 0.5 * math.sin(2 * math.pi * 2380 * dt))

        elif act == 1:
            # Overcast airfield wind + rhythmic laughing chuckle pulses
            wind = 0.08 * (0.6 + 0.4 * math.sin(2 * math.pi * 0.4 * lt)) * rng.uniform(-1, 1)
            pulse = max(0.0, math.sin(2 * math.pi * 3.8 * lt)) ** 2
            chuckle = 0.16 * pulse * math.sin(2 * math.pi * (210 + 40 * math.sin(2 * math.pi * 3.8 * lt)) * lt)
            val += wind + chuckle

        elif act == 2:
            # Piper L-4 prop engine drone + wind rush
            rpm = 92.0 + 14.0 * math.sin(2 * math.pi * 0.5 * lt)
            drone = 0.18 * (math.sin(2 * math.pi * rpm * lt) + 0.5 * math.sin(2 * math.pi * 2 * rpm * lt) + 0.25 * math.sin(2 * math.pi * 3 * rpm * lt))
            val += drone + 0.07 * rng.uniform(-1, 1)

        elif act == 3:
            # Rocket whoosh (0.0-1.9s) -> MASSIVE explosion boom at 2.0s!
            if lt < 2.0:
                whoosh_env = (lt / 2.0) ** 1.5
                val += 0.28 * whoosh_env * rng.uniform(-1, 1) * (0.7 + 0.3 * math.sin(2 * math.pi * (180 + 300 * lt) * lt))
            else:
                dt = lt - 2.0
                sub = 0.65 * math.exp(-dt * 2.2) * math.sin(2 * math.pi * (58 * math.exp(-dt * 0.9) + 22) * dt)
                crackle = 0.42 * math.exp(-dt * 3.0) * rng.uniform(-1, 1)
                val += sub + crackle

        elif act == 4:
            # Clean studio room + wooden pointer tap at 0.8s, 2.0s, 3.0s + bright ding at 2.2s
            for pt in (0.8, 2.0, 3.0):
                if pt <= lt < pt + 0.08:
                    dt = lt - pt
                    val += 0.30 * math.exp(-dt * 55) * math.sin(2 * math.pi * 680 * dt)
            if 2.2 <= lt < 3.4:
                dt = lt - 2.2
                val += 0.22 * math.exp(-dt * 3.5) * math.sin(2 * math.pi * 1760 * dt)

        samples[i] = max(-0.95, min(0.95, val))

    with wave.open(path, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(struct.pack("<" + "h" * total_samples, *(int(s * 32767) for s in samples)))
    print(f"Generated synchronized SFX track -> {path}")


def run(cmd):
    subprocess.run(cmd, check=True)


generate_sfx_wav(AUDIO_WAV)

# Encode each act to 1080x1920 @ 30fps with bold PulpSnip-style burned-in caption
act_mp4s = []
ref_mp4s = []
for idx, (folder, caption, ref_start) in enumerate(ACTS, 1):
    in_pat = f"{FRAMES_DIR}/{folder}/frame_%04d.png"
    out_act = f"{WORK}/act_{idx}.mp4"
    # 20 frames over 4.0s = 5fps source -> smooth 30fps via minterpolate (blend/mci) + crisp Lanczos upscale + unsharp + bold white caption with black border!
    vf = (
        "scale=1080:1920:flags=lanczos,"
        "unsharp=5:5:0.65:5:5:0.0,"
        "minterpolate=fps=30:mi_mode=blend,"
        f"drawtext=text='{caption}':fontcolor=white:fontsize=66:"
        "borderw=7:bordercolor=black:x=(w-text_w)/2:y=h-340"
    )
    run([
        "ffmpeg", "-y", "-loglevel", "error",
        "-framerate", "5", "-i", in_pat,
        "-vf", vf, "-t", str(ACT_DUR),
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18",
        out_act
    ])
    act_mp4s.append(out_act)

    # Matching 4.0s reference clip scaled to 1080x1920 for side-by-side comparison
    out_ref = f"{WORK}/ref_{idx}.mp4"
    run([
        "ffmpeg", "-y", "-loglevel", "error",
        "-ss", str(ref_start), "-t", str(ACT_DUR), "-i", REF_MP4,
        "-vf", "scale=1080:1920:flags=lanczos,fps=30",
        "-an", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18",
        out_ref
    ])
    ref_mp4s.append(out_ref)

# Concat our 5 acts + mux SFX audio -> final.mp4
concat_clone = f"{WORK}/clone_list.txt"
with open(concat_clone, "w") as f:
    for p in act_mp4s:
        f.write(f"file '{p}'\n")

run([
    "ffmpeg", "-y", "-loglevel", "error",
    "-f", "concat", "-safe", "0", "-i", concat_clone,
    "-i", AUDIO_WAV,
    "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest",
    FINAL_MP4
])
print(f"Built {FINAL_MP4}")

# Concat matching 5 reference clips -> ref_5acts.mp4, then hstack side-by-side -> compare.mp4
concat_ref = f"{WORK}/ref_list.txt"
with open(concat_ref, "w") as f:
    for p in ref_mp4s:
        f.write(f"file '{p}'\n")

ref_joined = f"{WORK}/ref_joined.mp4"
run([
    "ffmpeg", "-y", "-loglevel", "error",
    "-f", "concat", "-safe", "0", "-i", concat_ref,
    "-c:v", "copy", ref_joined
])

# Side-by-side compare.mp4 (1080x960: two 540x960 panels side-by-side with clear top labels)
run([
    "ffmpeg", "-y", "-loglevel", "error",
    "-i", ref_joined, "-i", FINAL_MP4,
    "-filter_complex",
    "[0:v]scale=540:960,drawbox=x=0:y=0:w=540:h=52:color=black@0.65:t=fill,"
    "drawtext=text='REFERENCE (PulpSnip RmxkjitYDWY)':fontcolor=white:fontsize=22:x=(w-text_w)/2:y=15[left];"
    "[1:v]scale=540:960,drawbox=x=0:y=0:w=540:h=52:color=black@0.65:t=fill,"
    "drawtext=text='OUR BLENDER CLONE (1080x1920)':fontcolor=yellow:fontsize=22:x=(w-text_w)/2:y=15[right];"
    "[left][right]hstack=inputs=2[v]",
    "-map", "[v]", "-map", "1:a",
    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "19", "-c:a", "aac", "-shortest",
    COMPARE_MP4
])
print(f"Built {COMPARE_MP4}")
