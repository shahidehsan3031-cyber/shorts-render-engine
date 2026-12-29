#!/usr/bin/env python3
"""Compare a rendered iteration against reference frames side-by-side and score with Gemini."""
import base64, json, os, sys, urllib.request

API_KEY = os.environ["GEMINI_API_KEY"]
ITER_NAME = sys.argv[1]
PAIRS = [
    ("/workspace/engine-research/media/frames/liked_pulpsnip_RmxkjitYDWY/frame_01.jpg", f"/workspace/engine-research/clone/renders/{ITER_NAME}/shot1_hangar.png", "Shot1_Hangar"),
    ("/workspace/engine-research/media/frames/liked_pulpsnip_RmxkjitYDWY/frame_02.jpg", f"/workspace/engine-research/clone/renders/{ITER_NAME}/shot2_captain.png", "Shot2_Captain"),
    ("/workspace/engine-research/media/frames/liked_pulpsnip_RmxkjitYDWY/frame_04.jpg", f"/workspace/engine-research/clone/renders/{ITER_NAME}/shot3_flight.png", "Shot3_Flight"),
    ("/workspace/engine-research/media/frames/liked_pulpsnip_RmxkjitYDWY/frame_06.jpg", f"/workspace/engine-research/clone/renders/{ITER_NAME}/shot4_diagram.png", "Shot4_Diagram"),
]

prompt_text = (
    "You are a harsh, brutally honest 3D Animation Supervisor comparing our headless Blender clone "
    f"({ITER_NAME}) against the reference YouTube Short frames (RmxkjitYDWY). "
    "For each pair, the FIRST image is the REFERENCE and the SECOND image is OUR CLONE.\n\n"
    "Return JSON (no markdown) with:\n"
    '{"overall_score": 1, "scores": {"realism": 1, "pose_motion": 1, "cloth_physics": 1, "lighting": 1, "camera_framing": 1, "character_layers": 1}, '
    '"mistakes": [{"shot": "...", "mistake": "...", "why": "...", "fix": "..."}], "summary": "..."}\n'
    "Scores are 1-10. Be brutally specific about face orientation, proportions, helmet/hair clipping, scarf drape, prop geometry, lighting mood, and framing."
)

parts = [{"text": prompt_text}]
for ref_p, clone_p, label in PAIRS:
    parts.append({"text": f"--- {label}: REFERENCE then CLONE ---"})
    for p, mime in [(ref_p, "image/jpeg"), (clone_p, "image/png")]:
        with open(p, "rb") as f:
            b64 = base64.b64encode(f.read()).decode("ascii")
        parts.append({"inline_data": {"mime_type": mime, "data": b64}})

url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-3-flash-preview:generateContent?key={API_KEY}"
req = urllib.request.Request(
    url,
    data=json.dumps({
        "contents": [{"parts": parts}],
        "generationConfig": {"temperature": 0.2, "responseMimeType": "application/json"}
    }).encode("utf-8"),
    headers={"Content-Type": "application/json"},
    method="POST",
)
with urllib.request.urlopen(req, timeout=120) as resp:
    out = json.loads(resp.read().decode("utf-8"))

text = out["candidates"][0]["content"]["parts"][0]["text"]
score_data = json.loads(text)
out_path = f"/workspace/engine-research/clone/renders/{ITER_NAME}/gemini_score.json"
with open(out_path, "w") as f:
    json.dump(score_data, f, indent=2)
print(json.dumps(score_data, indent=2))
