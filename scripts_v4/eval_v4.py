import os, sys, json, base64, time, urllib.request
from PIL import Image, ImageDraw, ImageFilter
import numpy as np

REF_PATH = "/workspace/engine-research/clone/renders/frame_match_v4/ref_captain_hq.png"
RENDER_PATH = sys.argv[1]
ITER_NUM = int(sys.argv[2])
OUT_DIR = "/workspace/engine-research/clone/renders/frame_match_v4"
os.makedirs(OUT_DIR, exist_ok=True)
SBS_PATH = f"{OUT_DIR}/captain_iter{ITER_NUM}_sbs.png"
JSON_PATH = f"{OUT_DIR}/captain_iter{ITER_NUM}_score.json"

ref = Image.open(REF_PATH).convert("RGB")
ren = Image.open(RENDER_PATH).convert("RGB").resize(ref.size, Image.LANCZOS)
w, h = ref.size

def ssim_gray(a, b):
    ia = Image.fromarray(a.astype(np.uint8))
    ib = Image.fromarray(b.astype(np.uint8))
    mu_a = np.array(ia.filter(ImageFilter.BoxBlur(4)), dtype=np.float64)
    mu_b = np.array(ib.filter(ImageFilter.BoxBlur(4)), dtype=np.float64)
    a64, b64 = a.astype(np.float64), b.astype(np.float64)
    def blur(x):
        mn, mx = x.min(), x.max()
        if mx - mn < 1e-9: return x
        u8 = ((x - mn) / (mx - mn) * 255.0).clip(0, 255).astype(np.uint8)
        return np.array(Image.fromarray(u8).filter(ImageFilter.BoxBlur(4)), dtype=np.float64) / 255.0 * (mx - mn) + mn
    sig_a2 = np.maximum(0.0, blur(a64 * a64) - mu_a * mu_a)
    sig_b2 = np.maximum(0.0, blur(b64 * b64) - mu_b * mu_b)
    sig_ab = blur(a64 * b64) - mu_a * mu_b
    C1, C2 = (0.01 * 255) ** 2, (0.03 * 255) ** 2
    num = (2 * mu_a * mu_b + C1) * (2 * sig_ab + C2)
    den = (mu_a**2 + mu_b**2 + C1) * (sig_a2 + sig_b2 + C2)
    return float(np.mean(num / den))

def rgb_to_lab(rgb):
    c = np.asarray(rgb, dtype=np.float64) / 255.0
    c = np.where(c > 0.04045, ((c + 0.055) / 1.055) ** 2.4, c / 12.92)
    X = c[...,0]*0.4124564 + c[...,1]*0.3575761 + c[...,2]*0.1804375
    Y = c[...,0]*0.2126729 + c[...,1]*0.7151522 + c[...,2]*0.0722000
    Z = c[...,0]*0.0193339 + c[...,1]*0.1191920 + c[...,2]*0.9503041
    X /= 0.95047; Z /= 1.08883
    def f(t): return np.where(t > 0.008856, np.cbrt(t), 7.787 * t + 16.0 / 116.0)
    fx, fy, fz = f(X), f(Y), f(Z)
    return np.stack([116*fy - 16, 500*(fx - fy), 200*(fy - fz)], axis=-1)

def fft_hf_mid_ratio(gray):
    f = np.abs(np.fft.fftshift(np.fft.fft2(gray - gray.mean())))
    cy, cx = f.shape[0] // 2, f.shape[1] // 2
    yy, xx = np.ogrid[:f.shape[0], :f.shape[1]]
    r = np.sqrt((yy - cy)**2 + (xx - cx)**2) / min(cy, cx)
    mid = f[(r >= 0.15) & (r < 0.45)].mean()
    hi = f[(r >= 0.45) & (r < 0.90)].mean()
    return round(float(hi / (mid + 1e-9)), 4)

ref_sm = np.array(ref.resize((270, 480), Image.LANCZOS))
ren_sm = np.array(ren.resize((270, 480), Image.LANCZOS))
ref_g = 0.299*ref_sm[:,:,0] + 0.587*ref_sm[:,:,1] + 0.114*ref_sm[:,:,2]
ren_g = 0.299*ren_sm[:,:,0] + 0.587*ren_sm[:,:,1] + 0.114*ren_sm[:,:,2]
ssim_val = round(ssim_gray(ref_g, ren_g), 4)

ref_lab = rgb_to_lab(ref_sm)
ren_lab = rgb_to_lab(ren_sm)
mask = np.ones((480, 270), dtype=bool)
mask[int(480*0.77):int(480*0.82), :] = False
pixel_de = float(np.mean(np.linalg.norm(ref_lab[mask] - ren_lab[mask], axis=-1)))
palette_de = float(np.linalg.norm(ref_lab[mask].mean(axis=0) - ren_lab[mask].mean(axis=0)))

regions = {"sky": (0.0, 0.30), "mid_hero": (0.35, 0.70), "ground": (0.72, 0.98)}
reg_de = {}
for rname, (y0, y1) in regions.items():
    a = ref_lab[int(480*y0):int(480*y1)].mean(axis=(0,1))
    b = ren_lab[int(480*y0):int(480*y1)].mean(axis=(0,1))
    reg_de[rname] = round(float(np.linalg.norm(a - b)), 2)

# Luminance percentiles + FFT grain
ren_full_g = np.array(ren.convert("L"), dtype=np.float64)
p05, p50, p95 = [round(float(x), 1) for x in np.percentile(ren_full_g, [5, 50, 95])]
fft_ratio = fft_hf_mid_ratio(ren_full_g)

obj_metrics = {
    "ssim": ssim_val,
    "palette_delta_e": round(palette_de, 2),
    "pixel_mean_delta_e": round(pixel_de, 2),
    "region_delta_e": reg_de,
    "lum_p05_p50_p95": [p05, p50, p95],
    "fft_hf_mid": fft_ratio,
}

hdr_h = 36
sbs = Image.new("RGB", (w * 2, h + hdr_h), (24, 28, 34))
sbs.paste(ref, (0, hdr_h))
sbs.paste(ren, (w, hdr_h))
d = ImageDraw.Draw(sbs)
d.text((w // 2 - 45, 10), "REFERENCE", fill=(230, 235, 240))
d.text((w + 40, 10), f"V4 ITER {ITER_NUM} | SSIM={ssim_val:.3f} | pal dE={palette_de:.1f} | pix dE={pixel_de:.1f}", fill=(255, 228, 120))
sbs.save(SBS_PATH)

API_KEY = os.environ.get("GEMINI_API_KEY", "")
with open(SBS_PATH, "rb") as f:
    sbs_b64 = base64.b64encode(f.read()).decode("ascii")
PROMPT = """You are an ultra-strict VFX look-dev critic comparing two vertical 9:16 frames side-by-side.
LEFT = REFERENCE frame from PulpSnip Short RmxkjitYDWY (ignore the "OUT LAUGHING" subtitle text overlay).
RIGHT = OUR headless Blender 5.3 V3 clone.

Score STRICTLY from 1 to 10 (10 = indistinguishable 1:1 visual match, 7 = very close photoreal world + matching character look with minor silhouette/detail diffs, 5 = recognizable layout but clearly rougher, 1 = unrelated).
Return ONLY valid JSON:
{
  "overall_score": 0.0,
  "axes": {
    "character_model_face": 1,
    "layers_costume": 1,
    "cloth_physics": 1,
    "materials_textures": 1,
    "lighting_grade": 1,
    "camera_lens": 1,
    "composition": 1,
    "environment_props": 1
  },
  "remaining_differences": [
    {"axis": "...", "gap": "exact visual difference vs reference", "concrete_fix": "exact actionable Blender/shader/mesh/texture/camera fix"}
  ],
  "biggest_blocker_to_10": "..."
}"""

payload = {
    "contents": [{"parts": [{"text": PROMPT}, {"inline_data": {"mime_type": "image/png", "data": sbs_b64}}]}],
    "generationConfig": {"temperature": 0.15, "responseMimeType": "application/json"},
}
out = None
for model in ["gemini-3-flash-preview", "gemini-2.5-flash", "gemini-3.1-flash-lite-preview", "gemini-2.5-flash-lite"]:
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={API_KEY}"
    req = urllib.request.Request(url, data=json.dumps(payload).encode("utf-8"), headers={"Content-Type": "application/json"}, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=120) as resp:
            out = json.loads(resp.read().decode("utf-8"))
        break
    except Exception as e:
        print(f"  [fallback] {model} failed: {e}; trying next")
        time.sleep(2)
if out is None:
    raise RuntimeError("All Gemini critic retries failed")
data = json.loads(out["candidates"][0]["content"]["parts"][0]["text"])
data["objective_metrics"] = obj_metrics
with open(JSON_PATH, "w") as f:
    json.dump(data, f, indent=2)
print(f"=== CAPTAIN V4 ITER {ITER_NUM} | GEMINI: {data.get('overall_score')}/10 | SSIM={ssim_val:.3f} | pal_dE={palette_de:.2f} | pix_dE={pixel_de:.2f} | p05/50/95={p05}/{p50}/{p95} | fft={fft_ratio} ===")
print("Axes:", json.dumps(data.get("axes")))
print("Region dE:", json.dumps(reg_de))
for diff in data.get("remaining_differences", [])[:6]:
    print(f"  - [{diff.get('axis')}] {diff.get('gap')} -> FIX: {diff.get('concrete_fix')}")
print("Blocker:", data.get("biggest_blocker_to_10"))
