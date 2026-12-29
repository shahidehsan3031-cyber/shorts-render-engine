# Handoff: realistic 3D Shorts engine

Start here if you are continuing this project in Grok Build. The project previously lived on a Linux machine under `/workspace/engine-research/`; older documents still mention those paths.

## Goal

Recreate PulpSnip's Short [RmxkjitYDWY](https://www.youtube.com/shorts/RmxkjitYDWY) ("He Put 6 Bazookas on a Paper Plane", 74.1 s) **frame by frame, 1:1**. Only **10/10** counts. The owner cares about ultra-HD visuals: convincing physics and gravity, real contact, and characters that move like humans, with clothes and hair that also respond to gravity. Build the scenes yourself; use the reference frames only for comparison.

See [docs/LINKS.md](docs/LINKS.md) for channels, communities, reference videos, tools and assets, and [docs/QA_LOG.md](docs/QA_LOG.md) for the owner's earlier questions and decisions.

## Standing rules

- **Never use CB's free Lite kit for characters.** Its NPCs are basic 2D puppets. Use high-quality 3D characters.
- **Free tools only.** No paid subscriptions, add-ons or cloud GPUs.
- **Match still frames before rendering any video.**
- **No artificial blur or grain.** The softness in the old reference was a low-quality screenshot, not PulpSnip's style. Always score against the sharp HQ reference (`reference/ref_captain_hq.png`, downscaled from the 1440×2560 60fps AV1 stream).
- **Add every mistake as a rule** in [docs/RULES.md](docs/RULES.md) (currently rules 1–40), as Mistake / Why / Rule for next time. Read that file before starting.
- Cap iteration rounds to a few tries to save usage. Render on the owner's laptop when it is available.
- License restrictions for an EU user: don't use Hunyuan3D 2.1, HY-Motion 1.0, GVHMR, AMASS or Ubisoft CHORD. See [docs/TOOLS.md](docs/TOOLS.md).
- Keep API keys in environment variables. Never commit secrets.

## Repository layout

| Path | Contents |
|---|---|
| `docs/` | Channel research ([report.md](docs/report.md)), [prompts.md](docs/prompts.md), tools, rules ([RULES.md](docs/RULES.md), rules 1–40), and frame-match reports ([FRAME_MATCH_V2.md](docs/FRAME_MATCH_V2.md), [FRAME_MATCH_V3.md](docs/FRAME_MATCH_V3.md), [FRAME_MATCH_V4.md](docs/FRAME_MATCH_V4.md)) |
| `skill/` | Reusable skill, starting at [skill/SKILL.md](skill/SKILL.md) |
| `scripts/` | Base NPC builder, props, asset downloader (`download_assets.py`), laptop wrapper (`run.py`), and v1–v3 scripts |
| `scripts_v3/` | v3 scripts at the path used by the existing GitHub workflow |
| `scripts_v4/` | **Latest completed captain round**: `match_captain_v4.py` (try 3), `match_captain_v4_iter1.py`, `match_captain_v4_iter2.py`, `eval_v4.py` |
| `reference/` | Sharp HQ reference (`reference/ref_captain_hq.png`), legacy references, comparisons (`reference/comparisons/`), shot list, and scorecards |
| `assets_v3/aircraft/` | MIT-licensed P-51 Mustang and its license |
| `.github/workflows/` | Existing manual GitHub Actions render workflow |

## Current best scores (all scored against HQ reference `reference/ref_captain_hq.png`)

| Frame | Gemini | SSIM | Palette ΔE | Pixel ΔE | Sky ΔE | Mid ΔE | Ground ΔE |
|---|---:|---:|---:|---:|---:|---:|---:|
| v3 iter6 (baseline on HQ ref) | 4.5/10 | 0.240 | 8.89 | 20.64 | 16.47 | 7.11 | **3.06** |
| v4 try 1 (laptop HIP) | 4.2/10 | **0.257** | 7.45 | 19.14 | 11.82 | 7.34 | 4.56 |
| v4 try 2 (laptop HIP) | 4.5/10 | 0.247 | 6.39 | 18.52 | 9.85 | 6.40 | 4.56 |
| **v4 try 3 (laptop HIP, best colour)** | **4.5/10** | 0.226 | **1.08** | **17.02** | **4.59** | **1.86** | 4.02 |

- **Best colour/palette match so far:** v4 try 3 (palette ΔE **1.08**, sky ΔE **4.59**, mid ΔE **1.86**).
- **Best structure (SSIM) so far:** v4 try 1 (**0.257**).
- Side-by-sides & crops:
  - [v4 try 3 side-by-side](reference/comparisons/v4_captain_iter3_sbs.png)
  - [v4 try 1 side-by-side](reference/comparisons/v4_captain_iter1_sbs.png)
  - [v4 try 3 character crop](reference/comparisons/v4_crop_chars_iter3.png)
  - [v4 try 3 coat crop](reference/comparisons/v4_crop_coat_iter3.png)
  - Full details in [docs/FRAME_MATCH_V4.md](docs/FRAME_MATCH_V4.md).

## Remaining blockers to 10/10 (in priority order)

The character is the main gap; the owner noted our render still looks too plastic compared with the reference:

1. **Coat fabric:** Use a real CC0 woven fabric PBR texture (wool or twill from Poly Haven, e.g. `denim_fabric_04` / `wool_boucle`, or ambientCG — both free, no login). Add modelled or sculpted fold wrinkles at the elbows, waist, and under the belt, plus pocket/lapel detail. Verify thread scale in pixels (1.5–3 px/thread, Rule 38).
2. **Outline:** Heavy, tight black silhouette contour matching the reference's measured thickness (~4–7 px on shadow side, ~2–3 px on lit side at 540×960 — avoid bloated inverted-hull halos), plus stronger interior Grease Pencil Line Art creases.
3. **Head, hair & face:** Match the reference's warm-toned rounded-square head, pompadour hair silhouette, and laughing face (happy arched brows, curved squinted eyes, black handlebar mustache, open laughing mouth — fix v4's angry brows). Use a 2D alpha face sprite drawn to match the reference.
4. **Scarf:** Model a folded, knotted pilot scarf with real volume draped across the chest (Rule 39), not a flat diagonal strip.
5. **Plane:** Deeper royal-blue fuselage matching the reference, the winged "W" emblem clearly visible on the camera-facing cowling (shrinkwrap or paint flush onto `+X` cowling), and a blue spinner cone with only a small silver tip (no large silver nose).
6. **Lighting & ground:** Soft contact shadows and form shading that seat the character into the muddy airfield. Bring ground ΔE back down to **≤ 3.0** (v3 iter6 was 3.06; v4 rose to 4.02).

After the captain frame hits 10/10, match the hangar, flight, and explosion frames before rendering full video.

## Render on the Windows laptop (verified working)

Laptop rendering is **verified working** on the owner's Windows 11 laptop (`LAPTOP-F0TMG517`, AMD Radeon RX 6550M 4 GB VRAM, 16 GB RAM, no CUDA):

- **Blender:** `C:\Program Files\Blender Foundation\Blender 5.3\blender.exe` (Blender 5.3.1).
- **Cycles HIP works** on the discrete RX 6550M (leave the integrated Radeon 760M disabled to preserve the 4 GB VRAM budget).
- **Speed:** **~12 s per frame** (10.8–13.9 s render time; ~31–35 s wall time including startup and scene build) at 540×960, 48 samples.
- **Working directory:** Keep files inside `C:\Users\shahi\ShortsEngine\` (when driven remotely via `CopyFromBox`, writes are restricted to the user's home folder — Rule 37).

Run in **PowerShell** from `C:\Users\shahi\ShortsEngine\` (or the repo root):

```powershell
$env:RENDER_ROOT = "C:\Users\shahi\ShortsEngine"
$blender = "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe"
$render = "C:\Users\shahi\ShortsEngine\renders\frame_match_v5\captain_v5_iter1.png"

& $blender --factory-startup -b --python-exit-code 1 --python scripts_v4\match_captain_v4.py -- $render
```

- `match_captain_v4.py` auto-selects Cycles HIP on the RX 6550M via `setup_cycles_device(scene)` (set `$env:V4_DEVICE = "CPU"` to force CPU).
- To download Poly Haven CC0 assets into a fresh checkout: `py scripts/download_assets.py`.

## Score a frame

`scripts_v4/eval_v4.py` scores against the HQ reference (`ref_captain_hq.png`) and requires `GEMINI_API_KEY` in the environment:

```powershell
$env:GEMINI_API_KEY = [Environment]::GetEnvironmentVariable("GEMINI_API_KEY", "User")
py scripts_v4/eval_v4.py $render 1
```

Higher SSIM is better; lower ΔE is better. Never commit API keys or secrets.
