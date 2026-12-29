import os, json, base64, urllib.request
from PIL import Image
import numpy as np

FRAMES = [
    ("hangar", "/workspace/engine-research/clone/renders/frame_match/ref_hangar.png"),
    ("captain", "/workspace/engine-research/clone/renders/frame_match/ref_captain.png"),
    ("flight", "/workspace/engine-research/clone/renders/frame_match/ref_flight.png"),
    ("explosion", "/workspace/engine-research/clone/renders/frame_match/ref_explosion.png"),
]

sample_ref = "/workspace/engine-research/clone/ref/frames/ref_001.jpg"
if os.path.exists(sample_ref):
    print("ref_001.jpg size:", Image.open(sample_ref).size)

def rgb_to_hex(rgb):
    return "#{:02x}{:02x}{:02x}".format(int(rgb[0]), int(rgb[1]), int(rgb[2]))

def laplacian_var(gray):
    lap = -4.0 * gray[1:-1, 1:-1] + gray[:-2, 1:-1] + gray[2:, 1:-1] + gray[1:-1, :-2] + gray[1:-1, 2:]
    return float(np.var(lap))

def measure_frame(name, path):
    im = Image.open(path).convert("RGB")
    w, h = im.size
    arr = np.array(im, dtype=np.float32)
    lum = 0.2126 * arr[:,:,0] + 0.7152 * arr[:,:,1] + 0.0722 * arr[:,:,2]
    pcts = {f"p{p:02d}": round(float(np.percentile(lum, p)), 1) for p in [1, 5, 25, 50, 75, 95, 99]}
    sh_mask = lum < np.percentile(lum, 20)
    md_mask = (lum >= np.percentile(lum, 35)) & (lum <= np.percentile(lum, 65))
    hi_mask = lum > np.percentile(lum, 85)
    sh_rgb, md_rgb, hi_rgb = arr[sh_mask].mean(axis=0), arr[md_mask].mean(axis=0), arr[hi_mask].mean(axis=0)
    hsv = np.array(im.convert("HSV"), dtype=np.float32)
    sat = hsv[:,:,1] / 255.0
    center_lum = float(lum[int(h*0.30):int(h*0.70), int(w*0.25):int(w*0.75)].mean())
    corners = np.concatenate([
        lum[:int(h*0.12), :int(w*0.15)].ravel(), lum[:int(h*0.12), int(w*0.85):].ravel(),
        lum[int(h*0.88):, :int(w*0.15)].ravel(), lum[int(h*0.88):, int(w*0.85):].ravel(),
    ])
    corner_lum = float(corners.mean())
    bands = {}
    for i, lbl in enumerate(["top_0_20", "upper_20_40", "mid_40_60", "lower_60_80", "bot_80_100"]):
        bands[lbl] = round(laplacian_var(lum[int(h*i*0.2):int(h*(i+1)*0.2), :]), 1)
    crop = lum[int(h*0.1):int(h*0.9), int(w*0.1):int(w*0.9)]
    crop = crop - crop.mean()
    f2 = np.abs(np.fft.fftshift(np.fft.fft2(crop))) ** 2
    cy, cx = f2.shape[0] // 2, f2.shape[1] // 2
    yy, xx = np.ogrid[:f2.shape[0], :f2.shape[1]]
    rr = np.sqrt(((yy - cy) / cy) ** 2 + ((xx - cx) / cx) ** 2)
    low_e = float(f2[(rr >= 0.02) & (rr < 0.20)].mean())
    mid_e = float(f2[(rr >= 0.20) & (rr < 0.55)].mean())
    high_e = float(f2[(rr >= 0.55) & (rr <= 0.95)].mean())
    return {
        "name": name, "size": [w, h], "luminance_percentiles": pcts,
        "tonal_colors": {
            "shadows": {"hex": rgb_to_hex(sh_rgb), "rgb": [round(float(x),1) for x in sh_rgb], "R_minus_B": round(float(sh_rgb[0]-sh_rgb[2]), 1)},
            "midtones": {"hex": rgb_to_hex(md_rgb), "rgb": [round(float(x),1) for x in md_rgb], "R_minus_B": round(float(md_rgb[0]-md_rgb[2]), 1)},
            "highlights": {"hex": rgb_to_hex(hi_rgb), "rgb": [round(float(x),1) for x in hi_rgb], "R_minus_B": round(float(hi_rgb[0]-hi_rgb[2]), 1)},
        },
        "saturation": {"mean": round(float(sat.mean()), 3), "p75": round(float(np.percentile(sat, 75)), 3), "p95": round(float(np.percentile(sat, 95)), 3)},
        "vignette": {"center_lum": round(center_lum, 1), "corner_lum": round(corner_lum, 1), "corner_to_center_ratio": round(corner_lum / (center_lum + 1e-6), 3)},
        "sharpness_laplacian_by_band": bands,
        "fft_spectrum": {"low_mean": round(low_e, 1), "mid_mean": round(mid_e, 1), "high_mean": round(high_e, 1), "high_to_mid_ratio": round(high_e / (mid_e + 1e-9), 4)},
    }

metrics = {name: measure_frame(name, path) for name, path in FRAMES}
API_KEY = os.environ.get("GEMINI_API_KEY", "")
PROMPT = "You are a senior VFX Look-Dev Supervisor and Cinematographer doing a forensic reverse-engineering breakdown of 4 reference frames from the viral 3D YouTube Short 'RmxkjitYDWY' (PulpSnip). Images in order: 1=hangar, 2=captain, 3=flight, 4=explosion.\n\nFor EACH frame, return a detailed JSON object under key 'frames' -> {hangar, captain, flight, explosion}, plus a top-level 'pipeline_verdict' object. Cover ALL of the following with exact visual evidence:\n1. world_vs_character_style: Is the world photoreal/photoscanned (Quixel/Megascans/Poly Haven/game-engine) or stylized 3D? How do the characters contrast (hybrid: flat 2D face sprite + thick ink outline on simple 3D body vs realistic PBR costume pieces like stitched leather, brass goggles, fabric jacket)?\n2. textures_and_assets: Exact texture types, apparent resolution/texel density, weathering/scratches/decals, and whether world assets look like Megascans/Sketchfab/game-engine/Unreal/Blender/Three.js.\n3. depth_and_atmosphere: DOF strength (f-stop feel), exact focus plane/distance, foreground/background blur, aerial perspective & haze density by depth layer.\n4. pbr_materials: Per visible material (skin/head, jacket fabric, scarf, metal fuselage, chrome, wood, mud/ground, foliage, fire/smoke), estimate roughness (0-1), metalness (0-1), specular highlight character, normal/bump micro-detail.\n5. color_grade_post: Shadow/mid/highlight tint, warm/cool split, S-curve contrast, saturation, bloom/halation, grain, vignette, sharpening.\n6. lighting: Key light direction (clock/elevation) and Kelvin temp, fill source, rim light, GI bounce color.\n7. outlines: WHICH exact objects have dark outlines and which do NOT, estimated px width at 540x960, color (pure black vs dark tinted), light-reactive or uniform.\n8. motion_blur: Where motion blur appears (camera shake, propellers, legs, debris, explosion) and strength.\n9. camera: Estimated 35mm-equivalent focal length (mm) / FOV, camera height (m), pitch/tilt/roll.\nReturn ONLY valid JSON."
parts = [{"text": PROMPT}]
for name, path in FRAMES:
    with open(path, "rb") as f:
        parts.append({"inline_data": {"mime_type": "image/png", "data": base64.b64encode(f.read()).decode("ascii")}})
url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-3-flash-preview:generateContent?key={API_KEY}"
payload = {"contents": [{"parts": parts}], "generationConfig": {"temperature": 0.15, "responseMimeType": "application/json"}}
req = urllib.request.Request(url, data=json.dumps(payload).encode("utf-8"), headers={"Content-Type": "application/json"}, method="POST")
with urllib.request.urlopen(req, timeout=180) as resp:
    out = json.loads(resp.read().decode("utf-8"))
gemini_data = json.loads(out["candidates"][0]["content"]["parts"][0]["text"])
with open("/workspace/engine-research/clone/lookdev_raw.json", "w") as f:
    json.dump({"pixel_metrics": metrics, "gemini_lookdev": gemini_data}, f, indent=2)
print("SAVED lookdev_raw.json")
for k, m in metrics.items():
    print(f"=== {k.upper()} ===")
    print("  lum pcts:", m["luminance_percentiles"])
    print("  tones:", {t: v["hex"] + f" (R-B={v['R_minus_B']})" for t, v in m["tonal_colors"].items()})
    print("  sat:", m["saturation"], "vignette:", m["vignette"]["corner_to_center_ratio"])
    print("  sharpness:", m["sharpness_laplacian_by_band"])
    print("  fft hf/mid:", m["fft_spectrum"]["high_to_mid_ratio"])
print("\nPIPELINE VERDICT:", json.dumps(gemini_data.get("pipeline_verdict", {}), indent=2)[:1500])