import os, json, urllib.request

BASE = os.path.join(os.getcwd(), "render_workspace", "assets_v3")
os.makedirs(BASE, exist_ok=True)

def fetch_json(url):
    req = urllib.request.Request(url, headers={"User-Agent": "GrokBot/1.0"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read().decode())

def download(url, dst):
    if os.path.exists(dst) and os.path.getsize(dst) > 0:
        return
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    req = urllib.request.Request(url, headers={"User-Agent": "GrokBot/1.0"})
    with urllib.request.urlopen(req, timeout=90) as r:
        data = r.read()
    with open(dst, "wb") as f:
        f.write(data)

# MIT P-51 Mustang GLB
download(
    "https://raw.githubusercontent.com/video-games-by-ai/angels-one-five/main/game/assets/models/mustang.glb",
    f"{BASE}/aircraft/angels_mustang.glb",
)

# Poly Haven CC0 3D models (fir_sapling_medium, grass_medium_01, barrel_03)
for model_id in ["fir_sapling_medium", "grass_medium_01", "barrel_03"]:
    j = fetch_json(f"https://api.polyhaven.com/files/{model_id}")
    res = "1k" if "1k" in j.get("gltf", {}) else "2k"
    entry = j["gltf"][res]["gltf"]
    mdir = f"{BASE}/models/{model_id}"
    download(entry["url"], f"{mdir}/{model_id}.gltf")
    for rel_path, info in entry.get("include", {}).items():
        download(info["url"], f"{mdir}/{rel_path}")

# Poly Haven CC0 Ground PBR textures
for tex_id in ["mud_forest", "aerial_grass_rock"]:
    j = fetch_json(f"https://api.polyhaven.com/files/{tex_id}")
    tdir = f"{BASE}/textures/{tex_id}"
    for map_key in ["Diffuse", "nor_gl", "Rough", "Displacement", "AO"]:
        if map_key in j and "2k" in j[map_key] and "jpg" in j[map_key]["2k"]:
            download(j[map_key]["2k"]["jpg"]["url"], f"{tdir}/{map_key}.jpg")

# Poly Haven CC0 Overcast HDRI
for hdri_id in ["kloofendal_48d_partly_cloudy_puresky", "belfast_open_field"]:
    j = fetch_json(f"https://api.polyhaven.com/files/{hdri_id}")
    download(j["hdri"]["2k"]["hdr"]["url"], f"{BASE}/hdri/{hdri_id}_2k.hdr")

print("All V3 assets fetched cleanly!")
