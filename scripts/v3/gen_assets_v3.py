import os, math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

OUT = "/workspace/engine-research/clone/assets_v3/generated"
os.makedirs(OUT, exist_ok=True)

# 1. Crisp 1024x1024 2D Laughing Face (matching ref_captain.png 1:1)
W = 1024
face = Image.new("RGBA", (W, W), (0, 0, 0, 0))
dr = ImageDraw.Draw(face)

# Bold arched eyebrows (thick rounded black strokes)
def thick_arc(draw, cx, cy, rx, ry, start_deg, end_deg, width, fill=(10, 12, 16, 255)):
    pts = []
    for i in range(48):
        t = math.radians(start_deg + (end_deg - start_deg) * i / 47.0)
        pts.append((cx + rx * math.cos(t), cy + ry * math.sin(t)))
    for i in range(len(pts) - 1):
        draw.line([pts[i], pts[i+1]], fill=fill, width=width)
    for px, py in [pts[0], pts[-1]]:
        r = width // 2
        draw.ellipse([px - r, py - r, px + r, py + r], fill=fill)

# Eyebrows (high happy arches, slightly tilted)
thick_arc(dr, 355, 315, 92, 46, 205, 338, 36)
thick_arc(dr, 669, 315, 92, 46, 202, 335, 36)

# Happy closed laughing eyes (^ ^)
thick_arc(dr, 355, 470, 80, 56, 205, 335, 34)
thick_arc(dr, 669, 470, 80, 56, 205, 335, 34)

# Wide open laughing D-mouth (flat slightly curved top, deep rounded bottom)
# Outer dark mouth shape
mouth_pts = []
# Top lip curve (slightly concave smile)
for i in range(30):
    u = i / 29.0
    x = 325 + u * 374
    y = 590 + 18 * math.sin(u * math.pi)
    mouth_pts.append((x, y))
# Bottom deep U curve
for i in range(40):
    u = i / 39.0
    t = u * math.pi
    x = 512 + 187 * math.cos(t)
    y = 590 + 198 * math.sin(t)
    mouth_pts.append((x, y))

dr.polygon(mouth_pts, fill=(14, 10, 12, 255))

# Bright white upper teeth bar inside mouth
teeth_pts = []
for i in range(24):
    u = i / 23.0
    x = 352 + u * 320
    y = 606 + 15 * math.sin(u * math.pi)
    teeth_pts.append((x, y))
for i in range(23, -1, -1):
    u = i / 23.0
    x = 358 + u * 308
    y = 650 + 16 * math.sin(u * math.pi)
    teeth_pts.append((x, y))
dr.polygon(teeth_pts, fill=(248, 248, 250, 255))

# Pinkish-crimson tongue at bottom of mouth
tongue_mask = Image.new("L", (W, W), 0)
ImageDraw.Draw(tongue_mask).polygon(mouth_pts, fill=255)
tongue_layer = Image.new("RGBA", (W, W), (0, 0, 0, 0))
tdr = ImageDraw.Draw(tongue_layer)
tdr.ellipse([405, 695, 619, 825], fill=(208, 72, 86, 255))
tdr.ellipse([435, 710, 589, 775], fill=(228, 96, 108, 255))
face.paste(tongue_layer, (0, 0), tongue_mask)

# Re-stroke crisp mouth outline
for i in range(len(mouth_pts)):
    p0 = mouth_pts[i]
    p1 = mouth_pts[(i + 1) % len(mouth_pts)]
    dr.line([p0, p1], fill=(10, 12, 16, 255), width=22)

face.save(f"{OUT}/face_captain_v3.png")

# 2. 2048x2048 WWII Aircraft Panel Lines + Rivets Bump Map + Edge Wear Mask
S = 2048
bump = Image.new("L", (S, S), 135)
bdr = ImageDraw.Draw(bump)
wear = Image.new("L", (S, S), 0)
wdr = ImageDraw.Draw(wear)

rng = random.Random(42)
# Panel grid seams
xs = [0, 256, 512, 768, 1024, 1280, 1536, 1792, 2048]
ys = [0, 220, 460, 720, 980, 1260, 1520, 1780, 2048]

for x in xs:
    bdr.line([(x, 0), (x, S)], fill=45, width=5)
    # Paint chipping along vertical panel seams
    for y in range(0, S, 18):
        if rng.random() < 0.45:
            r = rng.randint(3, 11)
            wdr.ellipse([x - r, y - r, x + r, y + r], fill=rng.randint(140, 255))
    # Rivet rows on both sides of seam
    for y in range(16, S, 24):
        for dx in (-14, 14):
            rx = (x + dx) % S
            bdr.ellipse([rx - 4, y - 4, rx + 4, y + 4], fill=215)
            bdr.ellipse([rx - 2, y - 2, rx + 2, y + 2], fill=80)
            if rng.random() < 0.22:
                wdr.ellipse([rx - 5, y - 5, rx + 5, y + 5], fill=rng.randint(110, 220))

for y in ys:
    bdr.line([(0, y), (S, y)], fill=45, width=5)
    for x in range(0, S, 18):
        if rng.random() < 0.45:
            r = rng.randint(3, 10)
            wdr.ellipse([x - r, y - r, x + r, y + r], fill=rng.randint(130, 250))
    for x in range(16, S, 24):
        for dy in (-14, 14):
            ry = (y + dy) % S
            bdr.ellipse([x - 4, ry - 4, x + 4, ry + 4], fill=215)
            bdr.ellipse([x - 2, ry - 2, x + 2, ry + 2], fill=80)

# Fine brushed aluminum micro-scratches & oil streaks
for _ in range(1600):
    x0 = rng.randint(0, S)
    y0 = rng.randint(0, S)
    ln = rng.randint(15, 110)
    bdr.line([(x0, y0), (x0 + ln, y0 + rng.randint(-3, 3))], fill=rng.randint(115, 155), width=1)
    if rng.random() < 0.18:
        wdr.line([(x0, y0), (x0 + ln, y0 + rng.randint(-2, 2))], fill=rng.randint(90, 200), width=rng.randint(1, 3))

bump = bump.filter(ImageFilter.GaussianBlur(0.8))
wear = wear.filter(ImageFilter.GaussianBlur(1.2))
bump.save(f"{OUT}/p51_rivet_bump.png")
wear.save(f"{OUT}/p51_wear_mask.png")

# 3. Crisp Weathered White Winged "W" + Starfield Decal (1024x1024 RGBA)
dec = Image.new("RGBA", (1024, 1024), (0, 0, 0, 0))
ddr = ImageDraw.Draw(dec)
# Winged W emblem centered
white = (232, 238, 246, 235)
# Bold W polygon
w_pts = [(330, 390), (390, 390), (445, 575), (512, 430), (579, 575), (634, 390), (694, 390),
         (606, 650), (552, 650), (512, 540), (472, 650), (418, 650)]
ddr.polygon(w_pts, fill=white)
# Stylized wing feathers flanking the W
for side in (-1, 1):
    for row, (y_off, x_len) in enumerate([(410, 230), (455, 195), (500, 155)]):
        x0 = 512 + side * 145
        x1 = 512 + side * (145 + x_len)
        ddr.polygon([(x0, y_off), (x1, y_off - 16), (x1 - side * 24, y_off + 20), (x0, y_off + 24)], fill=white)
# Scattered small white stars/dots around nose emblem (matching ref!)
for _ in range(85):
    sx = rng.randint(60, 964)
    sy = rng.randint(140, 884)
    sr = rng.randint(3, 9)
    ddr.ellipse([sx - sr, sy - sr, sx + sr, sy + sr], fill=(228, 234, 245, rng.randint(140, 225)))

# Slight weathering speckles on decal
arr = np.array(dec)
noise = np.random.default_rng(7).random((1024, 1024))
arr[:, :, 3] = np.where(noise < 0.08, (arr[:, :, 3] * 0.35).astype(np.uint8), arr[:, :, 3])
Image.fromarray(arr).save(f"{OUT}/p51_w_emblem.png")
print("Generated V3 textures cleanly in", OUT)

# 4. Tire Tread Bump Map (512x512)
timg = Image.new("L", (512, 512), 110)
tdr = ImageDraw.Draw(timg)
for y in range(0, 512, 24):
    tdr.rectangle([0, y, 512, y + 12], fill=220)
for x in range(0, 512, 48):
    tdr.rectangle([x, 0, x + 10, 512], fill=80)
timg.filter(ImageFilter.GaussianBlur(1.2)).save(f"{OUT}/tire_tread_bump.png")
