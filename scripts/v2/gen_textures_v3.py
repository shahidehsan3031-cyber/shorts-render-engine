import os, math, random
from PIL import Image, ImageDraw, ImageFilter

OUT_DIR = "/workspace/engine-research/clone/assets_v2/generated"
os.makedirs(OUT_DIR, exist_ok=True)

# 1. Crisp transparent white winged "W" insignia decal (512x512 RGBA)
def make_w_decal():
    S = 512
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    col = (225, 236, 248, 235)
    cx, cy = 256, 256
    # Stylized triple wing bars left & right
    for sgn in (-1, 1):
        for dy, ln, th in [(-46, 155, 20), (-10, 128, 17), (24, 96, 15)]:
            x0 = cx + sgn * 48
            x1 = cx + sgn * (48 + ln)
            y0 = cy + dy
            y1 = cy + dy - 18
            d.polygon([(x0, y0), (x1, y1), (x1 - sgn * 16, y1 + th), (x0, y0 + th)], fill=col)
    # Bold central W
    pts = [(cx - 72, cy - 42), (cx - 36, cy + 58), (cx, cy - 6), (cx + 36, cy + 58), (cx + 72, cy - 42)]
    d.line(pts, fill=col, width=24, joint="curve")
    # Small diamond below & star dot above
    d.polygon([(cx, cy + 78), (cx + 18, cy + 98), (cx, cy + 118), (cx - 18, cy + 98)], fill=col)
    d.ellipse((cx - 12, cy - 82, cx + 12, cy - 58), fill=col)
    # Subtle weathering speckles around decal
    rng = random.Random(31)
    for _ in range(90):
        px, py = rng.randint(40, S-40), rng.randint(40, S-40)
        r = rng.randint(2, 4)
        d.ellipse((px-r, py-r, px+r, py+r), fill=(215, 228, 242, rng.randint(90, 180)))
    img.save(f"{OUT_DIR}/p51_w_decal.png")
    print("Saved p51_w_decal.png")

# 2. Realistic open-branch tiered conifer/spruce tree silhouette card (512x768 RGBA)
# With REAL sky gaps between horizontal jagged boughs (NOT a solid cone!)
def make_spruce_tree_card():
    W, H = 512, 768
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    rng = random.Random(202)
    cx = W // 2
    # Tapered dark bark trunk
    d.polygon([(cx - 10, H), (cx + 10, H), (cx + 2, 40), (cx - 2, 40)], fill=(48, 42, 34, 255))

    # 11 distinct horizontal drooping bough tiers with OPEN SKY GAPS between them!
    tiers = [
        (85, 36), (135, 68), (190, 96), (250, 128), (315, 152),
        (385, 178), (455, 198), (525, 212), (595, 222), (665, 228), (725, 215)
    ]
    for y_tier, max_span in tiers:
        for sgn in (-1, 1):
            span = int(max_span * rng.uniform(0.82, 1.08))
            droop = int(span * 0.14)
            # Draw main bough + irregular needle clusters sticking up/out/down
            n_pts = max(8, span // 11)
            for k in range(n_pts):
                u = k / max(1, n_pts - 1)
                bx = cx + sgn * int(u * span)
                by = y_tier + int(u * droop) + rng.randint(-6, 6)
                # Each cluster has jagged needles
                for _ in range(11):
                    ang = rng.uniform(-math.pi, math.pi)
                    nl = rng.uniform(10, 26) * (1.0 - 0.35 * u)
                    nx, ny = bx + math.cos(ang) * nl, by + math.sin(ang) * nl
                    # Lighter tops, darker undersides (natural 3D depth!)
                    shade = 1.15 if ny < by else 0.72
                    g = int(min(255, rng.randint(74, 112) * shade))
                    r = int(min(255, g * rng.uniform(0.62, 0.76)))
                    b = int(min(255, g * rng.uniform(0.68, 0.84)))
                    d.line([(bx, by), (nx, ny)], fill=(r, g, b, 255), width=rng.randint(2, 4))
    # Jagged top leader spire
    for y in range(24, 95, 8):
        for _ in range(7):
            ang = rng.uniform(-math.pi, math.pi)
            nl = rng.uniform(8, 22)
            d.line([(cx, y), (cx + math.cos(ang)*nl, y + math.sin(ang)*nl)], fill=(64, 94, 72, 255), width=3)

    img.save(f"{OUT_DIR}/pine_branch_rgba.png")
    print("Updated pine_branch_rgba.png (open-branch spruce)")

# 3. Refined ultra-crisp Captain laughing face (1024x1024 RGBA)
def make_captain_face_v3():
    S = 1024
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    ink = (8, 10, 14, 255)

    def draw_thick_arc(cx, cy, rx, ry, a0_deg, a1_deg, width, color):
        pts = [(cx + rx * math.cos(math.radians(a0_deg + (a1_deg - a0_deg) * i / 48)),
                cy + ry * math.sin(math.radians(a0_deg + (a1_deg - a0_deg) * i / 48))) for i in range(49)]
        d.line(pts, fill=color, width=width, joint="curve")
        r = width // 2
        for px, py in (pts[0], pts[-1]):
            d.ellipse((px - r, py - r, px + r, py + r), fill=color)

    # Thick arched brows
    draw_thick_arc(325, 315, 115, 58, 206, 334, 48, ink)
    draw_thick_arc(699, 315, 115, 58, 206, 334, 48, ink)
    # Happy closed crescent eyes
    draw_thick_arc(340, 468, 86, 48, 204, 336, 36, ink)
    draw_thick_arc(684, 468, 86, 48, 204, 336, 36, ink)

    # Slightly tighter, punchier D-shaped laughing mouth matching ref_captain.png
    mouth_mask = Image.new("L", (S, S), 0)
    md = ImageDraw.Draw(mouth_mask)
    top_pts = [(265 + 494 * (i / 35.0), 560 + 20 * math.sin(math.pi * i / 35.0)) for i in range(36)]
    bot_pts = [(265 + 494 * (1.0 - i / 35.0), 564 + 215 * (math.sin(math.pi * (1.0 - i / 35.0)) ** 0.76)) for i in range(36)]
    poly = top_pts + bot_pts
    md.polygon(poly, fill=255)

    mouth_layer = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    mld = ImageDraw.Draw(mouth_layer)
    mld.polygon(poly, fill=(22, 6, 10, 255))
    teeth_poly = [(x, y - 6) for x, y in top_pts] + [(x, y + 52) for x, y in reversed(top_pts)]
    mld.polygon(teeth_poly, fill=(246, 246, 248, 255))
    mld.ellipse((345, 675, 679, 830), fill=(198, 76, 84, 255))
    img.paste(mouth_layer, (0, 0), mouth_mask)
    d.line(poly + [poly[0]], fill=ink, width=36, joint="curve")
    img.save(f"{OUT_DIR}/face_captain_laugh.png")
    print("Updated face_captain_laugh.png (v3)")

make_w_decal()
make_spruce_tree_card()
make_captain_face_v3()
