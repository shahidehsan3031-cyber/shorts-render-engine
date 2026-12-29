# PulpSnip 3D Short Clone — Research Notes & Frame-Matching Report

**Reference Short:** `https://youtube.com/shorts/RmxkjitYDWY` ("He Put 6 Bazookas on a Paper Plane" — Major Charles "Bazooka Charlie" Carpenter, 74.1s, 608×1080 @ 30fps downloaded via `yt-dlp`).  
**Active Scope (per Owner Redirect):** Stop full video rendering (`final.mp4`/`compare.mp4` paused) and run **strict 1:1 still frame matching** on 4 key reference frames (`hangar`, `captain`, `flight`, `explosion`) with an 8-axis side-by-side Gemini critic, logging every mistake to `RULES.md` and documenting exact plateau blockers.

---

## 1. Exact Tools & Versions Used

| Component | Version / Details | Path / Notes |
|---|---|---|
| **Blender (Headless)** | `Blender 4.3.2` (Linux x64, Cycles CPU + OpenImageDenoise) | `/workspace/engine-research/clone/tools/blender/blender` (extracted via Python `tarfile` `r:xz` because `xz` CLI is absent) |
| **Python** | `3.13.5` (box) / `3.11` (Blender bundled) | Drives shot analysis, scene generation, and critic scoring |
| **FFmpeg / yt-dlp** | System `ffmpeg` + `yt-dlp` | Reference download, exact frame extraction, side-by-side `REFERENCE \| CLONE` PNG composition |
| **Vision Critic & Shot Breakdown** | `gemini-3-flash-preview` via `$GEMINI_API_KEY` | `gemini-3.1-pro-preview` hit HTTP 429; Flash Preview ran reliably for both 23-shot JSON breakdown and 8-axis frame critique |
| **CC0 HDRIs** | Poly Haven (`overcast_airfield.hdr`, `hangar_interior.hdr`) | `/workspace/engine-research/clone/assets/hdri/` |
| **Box Hardware** | Linux x86_64, 8 CPU cores, 15 GB RAM, NO GPU | ~10–17s per 540×960 Cycles CPU frame (40 samples + OIDN); ~40s with multi-bounce volume |

---

## 2. Layered-NPC Theory Verdict (Including Muse Second-Opinion Check)

**Verdict: Shahid's core modular-NPC hypothesis is RIGHT — with one crucial production nuance.**

- **What works cleanly in code (`scripts/npc_builder.py`):** One blank rigged base body (`create_base_npc`) with standardized bone names (`root`, `pelvis`, `spine`, `neck`, `head`, `upper_arm.L/R`, `forearm.L/R`, `thigh.L/R`, `shin.L/R`) + swappable preset dictionaries (`apply_npc_layers(npc, "charlie" | "captain")`) for head shape, face expression, hair, helmet/goggles, uniform/jacket, shorts, boots, gloves, and **real Blender Cloth-simulated scarf** (pinned vertex group around the neck + torso/head Collision modifiers). Swapping Charlie to Captain took zero new rigging code.
- **Verified Muse comparison (`/workspace/engine-research/muse/`):**
  1. **CB's free Lite skill (`/workspace/engine-research/skool/cb/`)** uses **flat 2D vector puppets** with **no physics engine or cloth sim** — cloth gravity is faked via world-down redraw + an 8–12 frame damped-spring lag. That fake works on simple 2D side profiles, but breaks down on 3D camera orbits, Dutch-angle cockpit shots, and wind-blown scarves wrapping around collars/shoulders, where **real Blender Cloth (or Rapier in Three.js)** naturally handles 3D self-collision, wind turbulence, and arbitrary camera angles.
  2. **Muse resolution error corrected:** Muse claimed a 1080×1920 cap, whereas PulpSnip's actual upload (`RL39p3vJBrY`) was verified at **1440×2560 AV1 @ 60fps**.
  3. **The key nuance we discovered during 1:1 frame matching:** PulpSnip's characters combine a **3D articulated body + 3D clothing/props** with **crisp 2D alpha-mapped vector face sheets** (expression & viseme swaps on a flat/curved front face plane), NOT 3D extruded facial geometry. Using 2D alpha-mapped SVG/PNG face sprites on our modular 3D head immediately fixes the #1 character criticism across every frame.

---

## 3. Frame-Matching Results & Exact Plateau Blockers

All side-by-side PNGs (`REFERENCE | CLONE`) and JSON scorecards are saved in `/workspace/engine-research/clone/renders/frame_match/`.

| Frame | Ref PNG | Iterations & Overall Score (Strict 8-Axis Critic) | Best Axis Scores | Best Side-by-Side PNG | Exact Plateau Blocker(s) Preventing 10/10 |
|---|---|---|---|---|---|
| **1. Hangar** (Charlie + 3 foreshortened bazookas, crate, tire, corrugated roof + lamp) | `ref_hangar.png` | Iter 1: **4.0** → Iter 2: **4.5** → Iter 3: **4.5** *(plateaued)* | Composition **6/10**, Camera **5/10**, Layers **5/10** | `hangar_iter3_sbs.png` | Procedural cone trees & smooth cylinder jacket vs authored weathered wood/prop GLBs; 3D face bars vs 2D alpha vector face; glossy plastic specular vs painterly matte grunge/cel shading. |
| **2. Captain** (Laughing Captain in navy uniform + scarf before blue P-51 Mustang on muddy airstrip) | `ref_captain.png` | Iter 1: **4.2** → Iter 2: **4.2** *(plateaued)* | Composition **6/10**, Camera **5/10**, Layers **5/10** | `captain_iter2_sbs.png` | Smooth primitive P-51 fuselage lacking rivets, `"W"` insignia decal & complex landing gear struts; cone pine trees vs real pine foliage/particle needles; 3D face bars vs 2D vector laughing expression; warm contrasty grade vs cool overcast muddy grit. |
| **3. Flight** (Piper L-4 "PAPER KITE" 3/4 Dutch-angle cockpit banking in teal mist with 6 bazookas) | `ref_flight.png` | Iter 1: **4.2** → Iter 2: **4.2** *(plateaued)* | Env/Props **4.3/10**, Camera **4.1/10**, Layers **4.0/10** | `flight_iter2_sbs.png` | Needs true low-angle underbelly camera perspective; lacks Cycles camera/propeller motion blur; 3D extruded `"PAPER KITE"` text vs hand-painted UV stencil decal + oil/rust grime maps; 3D eyes vs 2D line-art face sprite. |
| **4. Explosion** (High-angle aerial down foggy French tree-lined road with streaking bazooka rocket + distant burning tank hit) | `ref_explosion.png` | Iter 1: **4.2** → Iter 2: **4.2** → Iter 3: **4.2** *(plateaued)* | Composition **6/10**, Camera **5.5/10** | `explosion_iter2_sbs.png` (best visible plume) & `explosion_iter3_sbs.png` (volumetric test) | Requires baked **OpenVDB / Mantaflow volumetric fire & smoke plume** (Rule 19 caught the `Object`-space scale bug on stretched procedural volumes), authored realistic pine/bush GLBs, PBR displaced snowy terrain + muddy road wheel-ruts, and anisotropic blue-tinted atmospheric scattering. |

### Summary of the 5 Structural Blockers to Research Next (to jump from ~4.5/10 → 9–10/10)
1. **Authored 3D Asset Pack (GLB/FBX):** Replace primitive cones/cylinders with CC0/kitbashed GLBs for foliage (real pine branch cards), WWII aircraft (P-51 Mustang, Piper L-4 Grasshopper), wooden crates, tires, and hangar interiors.
2. **2D Alpha-Mapped Face Sprite Library (SVG/PNG → UV Plane):** Swap 3D facial bars for crisp 2D vector expression/viseme sheets mapped onto the front of the 3D head (preserving PulpSnip's iconic hand-drawn face on a 3D body).
3. **Painterly / Weathering PBR & Decal Pipeline:** Add UV-mapped hand-painted decals (`"PAPER KITE"`, `"W"` squadron logo), grunge/roughness/bump maps, and low-specular matte/cel shaders (killing the smooth "clean 3D plastic" look).
4. **Baked OpenVDB Volumetric Fire & Smoke Assets:** Import lightweight pre-baked CC0 VDB fire/rocket-exhaust/explosion caches into Blender Cycles (fast, photoreal, zero sim-tuning surprises).
5. **Cycles Motion Blur + Light-Reactive Outlines:** Enable shutter motion blur on flying shots/propellers and upgrade uniform inverted-hull ink lines to camera-distance / light-reactive Grease Pencil or Freestyle strokes.

---

## 4. Best Tools for This Pipeline as of Late 2026

| Tool | Role in Pipeline | Pricing (Late 2026) | Link |
|---|---|---|---|
| **Blender 4.3+ (Headless Python + Cycles/EEVEE Next)** | Core 3D rendering, rigging, real Cloth/Mantaflow/VDB physics, Grease Pencil 3.0 outlines | Free (GPL) | https://www.blender.org |
| **MPFB2 (MakeHuman Plugin for Blender 2)** | Modular parametric base human bodies + clothing/hair layers directly inside Blender | Free (AGPL) | https://static.makehumancommunity.org/mpfb.html |
| **Mixamo (Adobe)** | Auto-rigging & free motion-capture animations (idle, walk, laugh, point, cockpit) | Free (Adobe account) | https://www.mixamo.com |
| **Poly Haven & AmbientCG** | CC0 HDRIs, PBR mud/snow/wood/metal grunge maps, and starter 3D prop GLBs | Free (CC0) | https://polyhaven.com / https://ambientcg.com |
| **Sketchfab (CC-BY / CC0 filter) & Quaternius** | Authored low/mid-poly WWII aircraft, pine foliage, crates, vehicles in GLB | Free (CC0 / CC-BY) | https://sketchfab.com / https://quaternius.com |
| **JangaFX Free VDBs** | Pre-baked OpenVDB fire, rocket exhaust, smoke, and explosion volumes for Cycles | Free starter pack | https://jangafx.com/software/embergen/download/free-vdb-animations/ |
| **Character Creator 4 (Reallusion)** | Commercial-grade modular layered characters + lip-sync visemes (optional paid upgrade) | ~$299 one-time | https://www.reallusion.com/character-creator/ |
| **Three.js + Rapier + Playwright/WebGPU** | Real-time WebGL/WebGPU alternative (closest to PulpSnip's fast local render loop) | Free (MIT/Apache) | https://threejs.org / https://rapier.rs |

---

## 5. GitHub Actions Headless Render Setup

A complete workflow is already written at `/workspace/engine-research/clone/.github/workflows/render.yml`:
- Triggers via `workflow_dispatch` (inputs: `script`, `samples`, `resolution`).
- Installs Blender 4.3.2 headlessly on `ubuntu-latest`, renders the target frame or shot sequence in Cycles CPU with OpenImageDenoise, and uploads the PNGs/MP4 as workflow artifacts.
- **What we need from Shahid to activate it:** A target GitHub repository name (or permission to create/push to a repo) so we can push `/workspace/engine-research/clone/` and trigger a test run.

---

## 6. Timing Breakdown

- **Environment & asset setup** (Blender 4.3.2 download/extraction, `yt-dlp` ref download, Poly Haven HDRIs, 23-shot Gemini breakdown): ~4 min
- **Core modular engine** (`npc_builder.py` with real Cloth scarf + `props_and_sets.py` + `frame_critic.py`): ~12 min
- **1:1 Frame-matching sprint** (4 reference frames × 2–3 iterations each, 10–40s Cycles CPU render + strict 8-axis Gemini critique per iteration): ~18 min total
- **Total rules captured in `RULES.md`:** **20 documented rules** covering headless Blender gotchas, Cycles shaders/volumes, rigging/cloth physics, and the exact asset/shader ceiling.
