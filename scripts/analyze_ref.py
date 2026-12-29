#!/usr/bin/env python3
"""Analyze reference Short with Gemini (reusing uploaded file if given) and write shot_list.json + shot_list.md."""
import json, os, sys, time, urllib.request, urllib.error

API_KEY = os.environ["GEMINI_API_KEY"]
VIDEO_PATH = "/workspace/engine-research/clone/ref/RmxkjitYDWY_hd.mp4"
OUT_JSON = "/workspace/engine-research/clone/ref/shot_list.json"
OUT_MD = "/workspace/engine-research/clone/ref/shot_list.md"

def req_json(url, data=None, headers=None, method=None):
    hdrs = headers or {}
    body = json.dumps(data).encode("utf-8") if isinstance(data, (dict, list)) else data
    r = urllib.request.Request(url, data=body, headers=hdrs, method=method)
    with urllib.request.urlopen(r, timeout=300) as resp:
        return json.loads(resp.read().decode("utf-8"))

file_uri = None
if len(sys.argv) > 1:
    st = req_json(f"https://generativelanguage.googleapis.com/v1beta/{sys.argv[1]}?key={API_KEY}")
    if st.get("state") == "ACTIVE":
        file_uri = st["uri"]
        print(f"Reusing ACTIVE file {sys.argv[1]}")

if not file_uri:
    file_size = os.path.getsize(VIDEO_PATH)
    init_url = f"https://generativelanguage.googleapis.com/upload/v1beta/files?key={API_KEY}"
    init_req = urllib.request.Request(
        init_url,
        data=json.dumps({"file": {"display_name": "RmxkjitYDWY_hd.mp4"}}).encode("utf-8"),
        headers={
            "X-Goog-Upload-Protocol": "resumable",
            "X-Goog-Upload-Command": "start",
            "X-Goog-Upload-Header-Content-Length": str(file_size),
            "X-Goog-Upload-Header-Content-Type": "video/mp4",
            "Content-Type": "application/json",
        },
        method="POST",
    )
    with urllib.request.urlopen(init_req, timeout=60) as resp:
        upload_url = resp.headers["X-Goog-Upload-URL"]
    with open(VIDEO_PATH, "rb") as f:
        vid_bytes = f.read()
    up_req = urllib.request.Request(
        upload_url,
        data=vid_bytes,
        headers={
            "Content-Length": str(file_size),
            "X-Goog-Upload-Offset": "0",
            "X-Goog-Upload-Command": "upload, finalize",
        },
        method="POST",
    )
    with urllib.request.urlopen(up_req, timeout=180) as resp:
        file_info = json.loads(resp.read().decode("utf-8"))["file"]
    file_name = file_info["name"]
    file_uri = file_info["uri"]
    for _ in range(60):
        st = req_json(f"https://generativelanguage.googleapis.com/v1beta/{file_name}?key={API_KEY}")
        if st.get("state") == "ACTIVE":
            break
        time.sleep(2)
    print(f"Uploaded and ACTIVE: {file_name}")

PROMPT = """You are a senior 3D Animation Technical Director reverse-engineering this 74-second vertical YouTube Short (RmxkjitYDWY) so we can rebuild it from scratch in Blender (Python, headless).

Return a single JSON object (no markdown fences) with this exact schema:
{
  "title": "...",
  "total_duration_s": 74.1,
  "overall_style": {
    "character_design": "exact breakdown of the base human/stickman body + head + layered clothes/hair/accessories",
    "outline_and_shading": "...",
    "color_grade": "...",
    "audio_and_voice": "...",
    "caption_style": "..."
  },
  "full_transcript": [{"start_s": 0.0, "end_s": 2.5, "text": "..."}],
  "shots": [
    {
      "shot_id": 1,
      "start_s": 0.0,
      "end_s": 3.5,
      "duration_s": 3.5,
      "camera": {"lens_mm": 28, "angle": "...", "movement": "..."},
      "environment": "...",
      "characters": [{"name": "...", "body": "...", "clothes_layers": "...", "hair_headgear": "...", "expression": "..."}],
      "actions": "...",
      "physics_events": "...",
      "lighting": "...",
      "color_grade": "...",
      "audio_sfx": "...",
      "text_overlay": "..."
    }
  ]
}

Be exhaustive and precise: list EVERY shot/cut across all 74 seconds, exact timestamps to 0.1s, every physics event (cloth/scarf sway, gravity, bazooka recoil, smoke/explosions, propeller spin, aircraft banking), every character layer, and the full spoken transcript with timestamps."""

models_to_try = ["gemini-3.1-pro-preview", "gemini-3-flash-preview", "gemini-2.5-flash"]
result_text = None
used_model = None
for m in models_to_try:
    try:
        print(f"Calling {m}...")
        gen_url = f"https://generativelanguage.googleapis.com/v1beta/models/{m}:generateContent?key={API_KEY}"
        payload = {
            "contents": [{
                "parts": [
                    {"file_data": {"mime_type": "video/mp4", "file_uri": file_uri}},
                    {"text": PROMPT},
                ]
            }],
            "generationConfig": {
                "temperature": 0.2,
                "responseMimeType": "application/json",
            }
        }
        out = req_json(gen_url, data=payload, headers={"Content-Type": "application/json"}, method="POST")
        result_text = out["candidates"][0]["content"]["parts"][0]["text"]
        used_model = m
        break
    except Exception as e:
        print(f"Model {m} failed: {e}")
        time.sleep(2)

if not result_text:
    sys.exit(1)

data = json.loads(result_text)
data["_model"] = used_model
with open(OUT_JSON, "w") as f:
    json.dump(data, f, indent=2)

md = [f"# Detailed Shot List: {data.get('title', 'RmxkjitYDWY')} (Model: {used_model})\n"]
ov = data.get("overall_style", {})
md.append("## Overall Style\n")
for k, v in ov.items():
    md.append(f"- **{k}**: {v}")
md.append("\n## Shots\n")
for s in data.get("shots", []):
    md.append(f"### Shot {s['shot_id']} ({s['start_s']}s - {s['end_s']}s, {s['duration_s']}s)")
    md.append(f"- **Camera**: {s.get('camera')}")
    md.append(f"- **Environment**: {s.get('environment')}")
    md.append(f"- **Characters**: {json.dumps(s.get('characters', []))}")
    md.append(f"- **Actions**: {s.get('actions')}")
    md.append(f"- **Physics**: {s.get('physics_events')}")
    md.append(f"- **Lighting**: {s.get('lighting')}")
    md.append(f"- **Audio/SFX**: {s.get('audio_sfx')}")
    md.append(f"- **Text Overlay**: {s.get('text_overlay')}\n")

with open(OUT_MD, "w") as f:
    f.write("\n".join(md))

print(f"Saved {len(data.get('shots', []))} shots using {used_model} -> {OUT_JSON}")
