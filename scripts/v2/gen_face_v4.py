import math
from PIL import Image, ImageDraw
OUT = "/workspace/engine-research/clone/assets_v2/generated/face_captain_laugh.png"
S = 1024
img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
d = ImageDraw.Draw(img)
ink = (8, 10, 14, 255)
def arc(cx, cy, rx, ry, a0, a1, w):
    pts = [(cx + rx * math.cos(math.radians(a0 + (a1 - a0) * i / 48)),
            cy + ry * math.sin(math.radians(a0 + (a1 - a0) * i / 48))) for i in range(49)]
    d.line(pts, fill=ink, width=w, joint="curve")
    r = w // 2
    for px, py in (pts[0], pts[-1]): d.ellipse((px-r, py-r, px+r, py+r), fill=ink)

arc(325, 310, 118, 56, 206, 334, 50)
arc(699, 310, 118, 56, 206, 334, 50)
arc(342, 466, 86, 46, 204, 336, 38)
arc(682, 466, 86, 46, 204, 336, 38)

mouth_mask = Image.new("L", (S, S), 0)
md = ImageDraw.Draw(mouth_mask)
top_pts = [(265 + 494 * (i / 35.0), 560 + 22 * math.sin(math.pi * i / 35.0)) for i in range(36)]
bot_pts = [(265 + 494 * (1.0 - i / 35.0), 564 + 210 * (math.sin(math.pi * (1.0 - i / 35.0)) ** 0.78)) for i in range(36)]
poly = top_pts + bot_pts
md.polygon(poly, fill=255)

ml = Image.new("RGBA", (S, S), (0, 0, 0, 0))
mld = ImageDraw.Draw(ml)
mld.polygon(poly, fill=(18, 6, 10, 255))
teeth_poly = [(x, y - 6) for x, y in top_pts] + [(x, y + 48) for x, y in reversed(top_pts)]
mld.polygon(teeth_poly, fill=(246, 246, 248, 255))
# Smaller lower red-coral tongue leaving dark cavity visible under teeth (just like ref!)
mld.ellipse((375, 705, 649, 835), fill=(186, 62, 72, 255))
img.paste(ml, (0, 0), mouth_mask)
d.line(poly + [poly[0]], fill=ink, width=38, joint="curve")
img.save(OUT)
print("Updated face_captain_laugh.png (v4)")
