"""Download free Poly Haven (CC0) assets listed in scripts/assets_manifest.json.

Default: only the ~160 MB set used by the v3 captain scene.
  py scripts/download_assets.py
  py scripts/download_assets.py --group legacy
  py scripts/download_assets.py --group all
The extra trees in the full set are large; avoid them on a 4 GB GPU.
"""
import argparse
import hashlib
import json
import os
import shutil
import urllib.request
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
MUSTANG_URL = "https://raw.githubusercontent.com/video-games-by-ai/angels-one-five/main/game/assets/models/mustang.glb"


def md5(path):
    h = hashlib.md5()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def download(url, dest, expected=None):
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.is_file() and dest.stat().st_size > 0:
        if not expected or md5(dest) == expected:
            return
    req = urllib.request.Request(url, headers={"User-Agent": "shorts-render-engine/1.0"})
    tmp = dest.with_name(dest.name + ".part")
    with urllib.request.urlopen(req, timeout=120) as r, open(tmp, "wb") as f:
        shutil.copyfileobj(r, f)
    if expected and md5(tmp) != expected:
        tmp.unlink()
        raise RuntimeError("Checksum mismatch: " + url)
    os.replace(tmp, dest)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--group", choices=["v3", "legacy", "extra", "all"], default="v3")
    ap.add_argument("--root", default=os.environ.get("RENDER_ROOT", str(REPO / "render_workspace")))
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()
    root = Path(args.root).expanduser().resolve()
    entries = json.loads((REPO / "scripts" / "assets_manifest.json").read_text(encoding="utf-8"))["files"]
    chosen = [e for e in entries if args.group == "all" or e["group"] == args.group]
    print("Downloading {} files ({:.1f} MB) into {}".format(len(chosen), sum(e["size"] for e in chosen) / 1e6, root))
    if args.dry_run:
        for e in chosen:
            print(e["path"], "<-", e["url"])
        return
    for e in chosen:
        dest = root / e["path"]
        download(e["url"], dest, None if e.get("allow_changed") else e["md5"])
        print(e["path"])
    if args.group in ("v3", "all"):
        dest = root / "assets_v3" / "aircraft" / "angels_mustang.glb"
        bundled = REPO / "assets_v3" / "aircraft" / "angels_mustang.glb"
        if bundled.is_file():
            if dest.resolve() != bundled.resolve():
                dest.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(bundled, dest)
        elif not dest.is_file():
            download(MUSTANG_URL, dest)
    print("Done.")


if __name__ == "__main__":
    main()
