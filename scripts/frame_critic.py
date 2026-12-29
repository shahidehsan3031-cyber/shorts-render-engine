#!/usr/bin/env python3
"""Strict 8-axis Gemini side-by-side frame critic & SBS PNG generator.

Usage: python3 frame_critic.py <frame_name> <iter_num> <ref_path> <ours_path>
Saves: /workspace/engine-research/clone/renders/frame_match/<frame_name>_iter<N>_sbs.png
       /workspace/engine-research/clone/renders/frame_match/<frame_name>_iter<N>_score.json
"""
import base64, json, os, subprocess, sys, urllib.request

API_KEY = os.environ["GEMINI_API_KEY"]
FRAME_NAME = sys.argv[1]
ITER_NUM = sys.argv[2]
REF_PATH = sys.argv[3]
OURS_PATH = sys.argv[4]

OUT_DIR = "/workspace/engine-research/clone/renders/frame_match"
os.makedirs(OUT_DIR, exist_ok=True)
SBS_PATH = f"{OUT_DIR}/{FRAME_NAME}_iter{ITER_NUM}_sbs.png"
JSON_PATH = f"{OUT_DIR}/{FRAME_NAME}_iter{ITER_NUM}_score.json"

# Compose crisp side-by-side PNG (540x960 | 540x960 -> 1080x960) with top labels
subprocess.run([
    "ffmpeg", "-y", "-loglevel", "error",
    "-i", REF_PATH, "-i", OURS_PATH,
    "-filter_complex",
    "[0:v]scale=540:960:flags=lanczos,drawbox=x=0:y=0:w=540:h=44:color=black@0.75:t=fill,"
    "drawtext=text='REFERENCE':fontcolor=white:fontsize=24:x=(w-text_w)/2:y=10[l];"
    f"[1:v]scale=540:960:flags=lanczos,drawbox=x=0:y=0:w=540:h=44:color=black@0.75:t=fill,"
    f"drawtext=text='CLONE {FRAME_NAME} iter{ITER_NUM}':fontcolor=yellow:fontsize=24:x=(w-text_w)/2:y=10[r];"
    "[l][r]hstack=inputs=2[v]",
    "-map", "[v]", "-frames:v", "1", SBS_PATH
], check=True)

with open(SBS_PATH, "rb") as f:
    sbs_b64 = base64.b64encode(f.read()).decode("ascii")

prompt = (
    f"You are a ruthless 1:1 Frame-Matching VFX Supervisor inspecting a side-by-side comparison for '{FRAME_NAME}' (Iteration {ITER_NUM}). "
    "LEFT = REFERENCE frame from PulpSnip Short RmxkjitYDWY. RIGHT = OUR headless Blender 4.3 clone.\n\n"
    "Score STRICTLY from 1 to 10 (10 = indistinguishable 1:1 match, 5 = recognizable layout/style but clearly rougher, 1 = unrelated). "
    "Return ONLY valid JSON:\n"
    "{\n"
    '  "overall_score": 0.0,\n'
    '  "axes": {\n'
    '    "character_model_face": 1,\n'
    '    "layers_costume": 1,\n'
    '    "cloth_physics": 1,\n'
    '    "materials_textures": 1,\n'
    '    "lighting_grade": 1,\n'
    '    "camera_lens": 1,\n'
    '    "composition": 1,\n'
    '    "environment_props": 1\n'
    "  },\n"
    '  "remaining_differences": [\n'
    '    {"axis": "...", "gap": "exact visual difference vs reference", "concrete_blender_fix": "exact actionable Blender/shader/mesh/camera fix"}\n'
    "  ],\n"
    '  "biggest_blocker_to_10": "..."\n'
    "}"
)

url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-3-flash-preview:generateContent?key={API_KEY}"
payload = {
    "contents": [{
        "parts": [
            {"text": prompt},
            {"inline_data": {"mime_type": "image/png", "data": sbs_b64}}
        ]
    }],
    "generationConfig": {"temperature": 0.15, "responseMimeType": "application/json"}
}
req = urllib.request.Request(url, data=json.dumps(payload).encode("utf-8"), headers={"Content-Type": "application/json"}, method="POST")
with urllib.request.urlopen(req, timeout=120) as resp:
    out = json.loads(resp.read().decode("utf-8"))

data = json.loads(out["candidates"][0]["content"]["parts"][0]["text"])
with open(JSON_PATH, "w") as f:
    json.dump(data, f, indent=2)

print(f"=== {FRAME_NAME} ITER {ITER_NUM} | OVERALL: {data.get('overall_score')}/10 ===")
print("Axes:", json.dumps(data.get("axes")))
for d in data.get("remaining_differences", [])[:6]:
    print(f"  - [{d.get('axis')}] {d.get('gap')} -> FIX: {d.get('concrete_blender_fix')}")
print("Blocker:", data.get("biggest_blocker_to_10"))
