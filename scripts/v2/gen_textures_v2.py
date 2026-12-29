import os, math, random
from PIL import Image, ImageDraw, ImageFilter
import numpy as np

OUT_DIR = "/workspace/engine-research/clone/assets_v2/generated"
os.makedirs(OUT_DIR, exist_ok=True)

def make_captain_face():
    S = 1024
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    ink = (10, 12, 16, 255)

    def draw_thick_arc(cx, cy, rx, ry, a0_deg, a1_deg, width, color):
        pts = []
        steps = 48
        for i in range(steps + 1):
            t = i / steps
            ang = math.radians(a0_deg + (a1_deg - a0_deg) * t)
            pts.append((cx + rx * math.cos(ang), cy + ry * math.sin(ang)))
        d.line(pts, fill=color, width=width, joint="curve")
        r = width // 2
        for px, py in (pts[0], pts[-1]):
            d.ellipse((px - r, py - r, px + r, py + r), fill=color)

    # Bolder, wider eyebrows matching ref_captain.png
    draw_thick_arc(315, 325, 118, 62, 205, 335, 44, ink)
    draw_thick_arc(709, 325, 118, 62, 205, 335, 44, ink)

    # Bolder, wider happy closed laughing eyes
    draw_thick_arc(328, 472, 92, 52, 202, 338, 34, ink)
    draw_thick_arc(696, 472, 92, 52, 202, 338, 34, ink)

    # Big expressive D-shaped laughing mouth
    mouth_mask = Image.new("L", (S, S), 0)
    md = ImageDraw.Draw(mouth_mask)
    top_pts, bot_pts = [], []
    for i in range(36):
        t = i / 35.0
        x = 240 + (784 - 240) * t
        y = 562 + 22 * math.sin(math.pi * t)
        top_pts.append((x, y))
    for i in range(36):
        t = 1.0 - i / 35.0
        x = 240 + (784 - 240) * t
        y = 566 + 240 * (math.sin(math.pi * t) ** 0.74)
        bot_pts.append((x, y))
    poly = top_pts + bot_pts
    md.polygon(poly, fill=255)

    mouth_layer = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    mld = ImageDraw.Draw(mouth_layer)
    mld.polygon(poly, fill=(28, 10, 14, 255))
    teeth_poly = [(x, y - 6) for x, y in top_pts] + [(x, y + 58) for x, y in reversed(top_pts)]
    mld.polygon(teeth_poly, fill=(248, 248, 250, 255))
    mld.line([(x, y + 58) for x, y in top_pts], fill=(160, 165, 175, 255), width=5)
    # Warm coral-pink tongue
    mld.ellipse((305, 675, 719, 865), fill=(212, 92, 98, 255))
    mld.ellipse((355, 690, 669, 800), fill=(235, 122, 126, 255))

    img.paste(mouth_layer, (0, 0), mouth_mask)
    d.line(poly + [poly[0]], fill=ink, width=32, joint="curve")
    img.save(f"{OUT_DIR}/face_captain_laugh.png")
    print("Updated face_captain_laugh.png (bold v2)")

def make_p51_fuselage():
    W, H = 2048, 1024
    rng = np.random.default_rng(42)
    base = np.zeros((H, W, 3), dtype=np.float32)
    base[:, :, 0] = 18.0
    base[:, :, 1] = 36.0
    base[:, :, 2] = 82.0

    # Brushed weathered metal mottling
    noise_small = rng.normal(0, 1.0, (H // 12, W // 12)).astype(np.float32)
    n_im = Image.fromarray(np.clip(noise_small * 38 + 128, 0, 255).astype(np.uint8)).resize((W, H), Image.BICUBIC)
    n_arr = (np.array(n_im, dtype=np.float32) - 128.0) / 128.0
    base += n_arr[:, :, None] * np.array([12.0, 16.0, 24.0])

    im = Image.fromarray(np.clip(base, 0, 255).astype(np.uint8))
    bump = Image.new("L", (W, H), 128)
    d = ImageDraw.Draw(im)
    bd = ImageDraw.Draw(bump)

    # Fine aircraft panel lines + subtle metallic rivets (NOT big snow dots!)
    for x in range(120, W, 175):
        d.line([(x, 0), (x, H)], fill=(8, 16, 38), width=4)
        d.line([(x + 4, 0), (x + 4, H)], fill=(65, 92, 138), width=2)
        bd.line([(x, 0), (x, H)], fill=55, width=4)
        for y in range(14, H, 18):
            d.ellipse((x - 7, y - 2, x - 3, y + 2), fill=(125, 148, 182))
            d.ellipse((x + 7, y - 2, x + 11, y + 2), fill=(125, 148, 182))
            bd.ellipse((x - 7, y - 2, x - 3, y + 2), fill=195)
            bd.ellipse((x + 7, y - 2, x + 11, y + 2), fill=195)

    for y in range(110, H, 145):
        d.line([(0, y), (W, y)], fill=(10, 20, 44), width=3)
        bd.line([(0, y), (W, y)], fill=70, width=3)

    # Subtle weathered edge scratches / tiny chipped rivets
    r2 = random.Random(19)
    for _ in range(160):
        sx = r2.randint(0, W - 1)
        sy = r2.randint(0, H - 1)
        rad = r2.randint(1, 2)
        c = r2.randint(145, 200)
        d.ellipse((sx - rad, sy - rad, sx + rad, sy + rad), fill=(c, c + 10, min(255, c + 24)))

    # Crisp weathered white winged "W" insignia on nose flanks (u around 0.65..0.82 -> x ~ 1350..1650!)
    # Note: in our lofted fuselage, station 0 is tail (-3.6), station 6 is nose (2.65)!
    # So nose cheek is at U ~ 0.68..0.82 -> x = 1480!
    def draw_winged_w(cx, cy, sc=1.0):
        col = (210, 224, 240)
        for sgn in (-1, 1):
            for dy, ln, th in [(-28, 130, 15), (-4, 108, 13), (18, 84, 11)]:
                x0 = cx + sgn * 36 * sc
                x1 = cx + sgn * (36 + ln) * sc
                y0 = cy + dy * sc
                y1 = cy + (dy - 14) * sc
                d.polygon([(x0, y0), (x1, y1), (x1 - sgn * 14 * sc, y1 + th * sc), (x0, y0 + th * sc)], fill=col)
        pts = [
            (cx - 56 * sc, cy - 30 * sc), (cx - 28 * sc, cy + 44 * sc),
            (cx, cy - 4 * sc), (cx + 28 * sc, cy + 44 * sc), (cx + 56 * sc, cy - 30 * sc),
        ]
        d.line(pts, fill=col, width=int(18 * sc), joint="curve")
        d.ellipse((cx - 10 * sc, cy - 58 * sc, cx + 10 * sc, cy - 38 * sc), fill=col)
        d.polygon([(cx, cy + 62 * sc), (cx + 14 * sc, cy + 78 * sc), (cx, cy + 94 * sc), (cx - 14 * sc, cy + 78 * sc)], fill=col)

    # In cylinder UV: k=0 is +Y (right flank), k=n/2 is -Y (left/camera-facing flank -> V=0.50!)
    # Place winged W right at V=0.50 (y=512) and V=0.0 (y=20) at nose cheek x=1420!
    draw_winged_w(1420, 512, 1.05)
    draw_winged_w(1420, 120, 1.05)

    # Dark exhaust soot band right above the W (V ~ 0.42 -> y ~ 430)
    soot = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(soot)
    sd.ellipse((900, 385, 1750, 445), fill=(6, 8, 12, 130))
    soot = soot.filter(ImageFilter.GaussianBlur(20))
    im.paste(soot, (0, 0), soot)

    im.save(f"{OUT_DIR}/p51_fuselage_albedo.png")
    bump.filter(ImageFilter.GaussianBlur(1)).save(f"{OUT_DIR}/p51_fuselage_bump.png")
    print("Updated p51_fuselage_albedo.png (fine rivets + nose-cheek W)")

make_captain_face()
make_p51_fuselage()
