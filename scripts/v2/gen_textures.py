import os, math, random
from PIL import Image, ImageDraw, ImageFilter
import numpy as np

OUT_DIR = "/workspace/engine-research/clone/assets_v2/generated"
os.makedirs(OUT_DIR, exist_ok=True)

# ---------------------------------------------------------
# 1. CAPTAIN LAUGHING 2D FACE SPRITE (1024x1024 RGBA)
# Exact match to ref_captain.png:
#   - Curved thick dark eyebrows (smooth upward arches)
#   - Happy closed crescent eyes (smooth upward curves)
#   - Wide D-shaped open laughing mouth with white top teeth strip
#     and coral-pink curved tongue inside dark maroon cavity
# ---------------------------------------------------------
def make_captain_face():
    S = 1024
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    ink = (18, 22, 28, 255)

    def draw_thick_arc(cx, cy, rx, ry, a0_deg, a1_deg, width, color):
        pts = []
        steps = 40
        for i in range(steps + 1):
            t = i / steps
            ang = math.radians(a0_deg + (a1_deg - a0_deg) * t)
            pts.append((cx + rx * math.cos(ang), cy + ry * math.sin(ang)))
        d.line(pts, fill=color, width=width, joint="curve")
        r = width // 2
        for px, py in (pts[0], pts[-1]):
            d.ellipse((px - r, py - r, px + r, py + r), fill=color)

    # Eyebrows (thick smooth upward arches, slightly tilted)
    draw_thick_arc(345, 390, 95, 48, 205, 335, 30, ink)
    draw_thick_arc(679, 390, 95, 48, 205, 335, 30, ink)

    # Happy closed laughing eyes (smooth curved crescents beneath brows)
    draw_thick_arc(355, 505, 72, 42, 200, 340, 22, ink)
    draw_thick_arc(669, 505, 72, 42, 200, 340, 22, ink)

    # Wide D-shaped open laughing mouth
    # Top lip curve + deep rounded bottom bowl
    mouth_mask = Image.new("L", (S, S), 0)
    md = ImageDraw.Draw(mouth_mask)
    top_pts = []
    for i in range(31):
        t = i / 30.0
        x = 305 + (719 - 305) * t
        # gentle downward dip in middle for joyful grin
        y = 578 + 16 * math.sin(math.pi * t)
        top_pts.append((x, y))
    bot_pts = []
    for i in range(31):
        t = 1.0 - i / 30.0
        x = 305 + (719 - 305) * t
        y = 582 + 178 * (math.sin(math.pi * t) ** 0.78)
        bot_pts.append((x, y))
    poly = top_pts + bot_pts
    md.polygon(poly, fill=255)

    # Paint mouth interior on separate RGBA layer then mask
    mouth_layer = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    mld = ImageDraw.Draw(mouth_layer)
    # Dark maroon-charcoal interior
    mld.polygon(poly, fill=(38, 16, 22, 255))
    # White upper teeth strip
    teeth_poly = []
    for x, y in top_pts:
        teeth_poly.append((x, y - 4))
    for x, y in reversed(top_pts):
        teeth_poly.append((x, y + 42))
    mld.polygon(teeth_poly, fill=(244, 244, 246, 255))
    # Subtle teeth divider line
    mld.line([(x, y + 42) for x, y in top_pts], fill=(175, 180, 190, 255), width=4)
    # Coral-pink tongue dome in lower half
    mld.ellipse((355, 655, 669, 805), fill=(215, 102, 108, 255))
    mld.ellipse((395, 665, 629, 755), fill=(232, 128, 132, 255))

    # Composite masked mouth interior
    img.paste(mouth_layer, (0, 0), mouth_mask)

    # Crisp thick dark mouth outline
    d.line(poly + [poly[0]], fill=ink, width=22, joint="curve")

    # Slight AA downscale/upscale polish
    img = img.filter(ImageFilter.SMOOTH_MORE)
    img.save(f"{OUT_DIR}/face_captain_laugh.png")
    print("Saved face_captain_laugh.png")

# ---------------------------------------------------------
# 2. P-51 MUSTANG FUSELAGE ALBEDO + BUMP (2048x1024)
# Deep navy-cobalt blue with rivets, panel lines, white
# winged "W" squadron insignia, speckles, and exhaust soot
# ---------------------------------------------------------
def make_p51_fuselage():
    W, H = 2048, 1024
    rng = np.random.default_rng(42)

    # Base deep cobalt navy blue with subtle tonal mottling
    base = np.zeros((H, W, 3), dtype=np.float32)
    base[:, :, 0] = 24.0
    base[:, :, 1] = 44.0
    base[:, :, 2] = 92.0

    # Low-freq painterly weathering variation
    noise_small = rng.normal(0, 1.0, (H // 16, W // 16, 1)).astype(np.float32)
    noise_im = Image.fromarray(np.clip(noise_small[:, :, 0] * 40 + 128, 0, 255).astype(np.uint8)).resize((W, H), Image.BICUBIC)
    n_arr = (np.array(noise_im, dtype=np.float32) - 128.0) / 128.0
    base += n_arr[:, :, None] * np.array([10.0, 14.0, 22.0])

    im = Image.fromarray(np.clip(base, 0, 255).astype(np.uint8))
    bump = Image.new("L", (W, H), 128)
    d = ImageDraw.Draw(im)
    bd = ImageDraw.Draw(bump)

    # Metallic panel seams + rows of tiny silver/white rivets
    for x in range(120, W, 190):
        d.line([(x, 0), (x, H)], fill=(12, 22, 48), width=4)
        d.line([(x + 4, 0), (x + 4, H)], fill=(70, 95, 140), width=2)
        bd.line([(x, 0), (x, H)], fill=60, width=4)
        for y in range(16, H, 22):
            d.ellipse((x - 10, y - 3, x - 4, y + 3), fill=(155, 175, 205))
            d.ellipse((x + 8, y - 3, x + 14, y + 3), fill=(155, 175, 205))
            bd.ellipse((x - 10, y - 3, x - 4, y + 3), fill=210)
            bd.ellipse((x + 8, y - 3, x + 14, y + 3), fill=210)

    for y in range(140, H, 180):
        d.line([(0, y), (W, y)], fill=(14, 26, 54), width=3)
        bd.line([(0, y), (W, y)], fill=75, width=3)
        for x in range(20, W, 26):
            d.ellipse((x - 2, y - 10, x + 2, y - 6), fill=(140, 162, 195))
            bd.ellipse((x - 2, y + 6, x + 2, y + 10), fill=200)
            bd.ellipse((x - 2, y - 10, x + 2, y - 6), fill=200)

    # Scattered chipped paint / white rivet speckles (very visible on ref fuselage!)
    r2 = random.Random(7)
    for _ in range(420):
        sx = r2.randint(0, W - 1)
        sy = r2.randint(0, H - 1)
        rad = r2.randint(2, 5)
        c = r2.randint(155, 220)
        d.ellipse((sx - rad, sy - rad, sx + rad, sy + rad), fill=(c, c + 10, min(255, c + 25)))

    # Crisp white winged "W" emblem on BOTH sides of nose cheek
    def draw_winged_w(cx, cy, sc=1.0):
        col = (218, 228, 240)
        # Left & right stylized wing bars
        for sgn in (-1, 1):
            for k, (dy, ln, th) in enumerate([(-28, 125, 16), (-4, 105, 14), (18, 82, 12)]):
                x0 = cx + sgn * 36 * sc
                x1 = cx + sgn * (36 + ln) * sc
                y0 = cy + dy * sc
                y1 = cy + (dy - 14) * sc
                d.polygon([
                    (x0, y0), (x1, y1),
                    (x1 - sgn * 14 * sc, y1 + th * sc),
                    (x0, y0 + th * sc)
                ], fill=col)
        # Central W chevron
        pts = [
            (cx - 56 * sc, cy - 32 * sc),
            (cx - 28 * sc, cy + 44 * sc),
            (cx, cy - 4 * sc),
            (cx + 28 * sc, cy + 44 * sc),
            (cx + 56 * sc, cy - 32 * sc),
        ]
        d.line(pts, fill=col, width=int(18 * sc), joint="curve")
        # Small star above W
        d.ellipse((cx - 10 * sc, cy - 58 * sc, cx + 10 * sc, cy - 38 * sc), fill=col)
        # Small diamond below W
        d.polygon([(cx, cy + 62 * sc), (cx + 14 * sc, cy + 78 * sc), (cx, cy + 94 * sc), (cx - 14 * sc, cy + 78 * sc)], fill=col)

    # Cylinder UV maps theta around V (y): place insignia on both flanks
    draw_winged_w(860, 260, 1.15)
    draw_winged_w(860, 760, 1.15)

    # Exhaust soot streaks
    soot = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(soot)
    for y_center in (165, 855):
        sd.ellipse((300, y_center - 45, 1300, y_center + 45), fill=(8, 10, 14, 115))
    soot = soot.filter(ImageFilter.GaussianBlur(24))
    im.paste(soot, (0, 0), soot)

    im.save(f"{OUT_DIR}/p51_fuselage_albedo.png")
    bump.filter(ImageFilter.GaussianBlur(1)).save(f"{OUT_DIR}/p51_fuselage_bump.png")
    print("Saved p51_fuselage_albedo.png & bump")

# ---------------------------------------------------------
# 3. PINE BRANCH ALPHA CARD (512x512 RGBA)
# Photorealistic conifer bough with individual needle twigs
# ---------------------------------------------------------
def make_pine_branch():
    S = 512
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    rng = random.Random(101)

    # Central woody stem
    d.line([(S // 2, S - 20), (S // 2, 35)], fill=(45, 38, 30, 255), width=12)

    # Layered lateral sub-branches with hundreds of conifer needles
    for level in range(18):
        t = level / 17.0
        y = int(S - 55 - t * (S - 110))
        span = int((1.0 - 0.72 * t) * 215)
        for sgn in (-1, 1):
            bx = S // 2 + sgn * span
            by = y - int(25 + rng.uniform(-10, 15))
            d.line([(S // 2, y), (bx, by)], fill=(38, 46, 36, 255), width=max(3, int(7 * (1 - t))))
            # Draw dense needle tufts along branch
            n_tufts = int(28 * (1.0 - 0.45 * t))
            for k in range(n_tufts):
                u = k / max(1, n_tufts - 1)
                px = S // 2 + (bx - S // 2) * u
                py = y + (by - y) * u
                for _ in range(9):
                    ang = rng.uniform(0, 2 * math.pi)
                    nlen = rng.uniform(14, 34) * (1.0 - 0.3 * t)
                    nx = px + math.cos(ang) * nlen
                    ny = py + math.sin(ang) * nlen
                    # Cool forest conifer green with slight tip brightening
                    g = rng.randint(58, 96) + int(18 * u)
                    r = int(g * rng.uniform(0.58, 0.74))
                    b = int(g * rng.uniform(0.68, 0.88))
                    d.line([(px, py), (nx, ny)], fill=(r, g, b, 255), width=rng.randint(2, 4))

    img.save(f"{OUT_DIR}/pine_branch_rgba.png")
    print("Saved pine_branch_rgba.png")

# ---------------------------------------------------------
# 4. AIRCRAFT TIRE TREAD BUMP (512x512)
# ---------------------------------------------------------
def make_tire_tread():
    S = 512
    img = Image.new("L", (S, S), 90)
    d = ImageDraw.Draw(img)
    # Deep diamond / chevron tread blocks
    step = 32
    for y in range(0, S, step):
        for x in range(0, S, step):
            pts = [
                (x + step // 2, y + 3),
                (x + step - 3, y + step // 2),
                (x + step // 2, y + step - 3),
                (x + 3, y + step // 2),
            ]
            d.polygon(pts, fill=230)
    img = img.filter(ImageFilter.GaussianBlur(1.5))
    img.save(f"{OUT_DIR}/tire_tread_bump.png")
    print("Saved tire_tread_bump.png")

make_captain_face()
make_p51_fuselage()
make_pine_branch()
make_tire_tread()
print("ALL GENERATED TEXTURES DONE")
