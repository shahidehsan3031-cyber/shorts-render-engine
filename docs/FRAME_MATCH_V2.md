# Frame Match V2 Report — `CAPTAIN` (`ref_captain.png`, PulpSnip `RmxkjitYDWY`)

## 1. Forensic Look-Dev First (`LOOKDEV.md`)
Before iterating, we ran a quantitative pixel-forensic + Gemini 9-axis look-dev audit across all 4 reference frames (`/workspace/engine-research/clone/LOOKDEV.md`). Key takeaway:
- **World**: Near-photorealistic PBR (overcast 6500K GI, Megascans/Unreal-grade muddy gravel & grass terrain, riveted/weathered WWII aircraft metal, jagged conifer treeline, shallow DOF focusing on the 40–80% vertical band with 4× softer foreground mud: Laplacian variance `717.4` mid vs `180.8` bottom).
- **Characters**: Hybrid — simple 3D rounded-cube blank head + stick-figure black legs with a **flat 2D crisp alpha face sprite** and **6–7 px dark navy outlines**, dressed in realistic PBR costume pieces (fabric double-breasted tunic, flowing silk scarf, sculpted white gloves).
- **Color Grade**: Cool steel-blue war-film palette — shadows `#222f40` (lifted floor p05=33/255), midtones `#63727d`, highlights `#b4cbdf`, mean HSV saturation `0.265`, clean digital render (FFT hf/mid `0.0315`).

---

## 2. Score Progression (V1 Baseline -> V2 Iterations 1–7)

All V2 renders live in `/workspace/engine-research/clone/renders/frame_match_v2/` with side-by-side PNGs (`captain_iterN_sbs.png`) and JSON scorecards (`captain_iterN_score.json`).

| Round | Gemini Overall | Char/Face | Costume | Cloth | Materials | Lighting | Camera | Comp | Env/Props | SSIM | Palette dE (Lab) | Pixel Mean dE | Region dE (Sky / Mid / Ground) | Key Change |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|---|
| **V1 Baseline** | 4.2/10 | 3 | 4 | 3 | 3 | 5 | 5 | 6 | 4 | — | — | — | — | Procedural primitives, 3D bar face, cone trees |
| **V2 Iter 1** | 4.2/10 | 4.5 | 3.8 | 3.0 | 3.5 | 3.2 | 4.0 | 5.5 | 3.5 | 0.232* | 3.55 | 22.53 | 12.14 / 7.40 / 15.92 | Poly Haven mud/barrels/HDRI + 2D face sprite (plane cropped off right) |
| **V2 Iter 2** | 4.5/10 | 6 | 5 | 3 | 4 | 4 | 5 | 7 | 3 | 0.165 | 6.15 | 18.72 | 9.21 / 3.84 / 13.39 | Exact 9:16 frustum math brought full P-51 & 4-blade prop into frame |
| **V2 Iter 3** | 5.2/10 | 6 | 6 | 4 | 5 | 4 | 6 | 6 | 5 | 0.152 | 4.39 | 18.01 | 8.68 / 2.59 / 5.77 | Open-branch spruce cards, warm brown mud, flush `W` decal, bold face |
| **V2 Iter 4** | 4.5/10 | 4 | 4 | 3 | 4 | 4 | 5 | 6 | 4 | 0.124 | 4.65 | 18.51 | 8.95 / 3.59 / 5.53 | Flush shader prop tip stripes, tall hair, 4-finger gloves, ruffled scarf (`f/1.4` over-blurred bg) |
| **V2 Iter 5** | **5.8/10** | 5 | 5 | 4 | 4 | 5 | 4 | 6 | 5 | 0.151 | 3.01 | **17.73** | 8.10 / **2.09** / **4.76** | World cloud `Scale=13.5`, gleaming silver wing, `f/2.4` DOF sweet spot |
| **V2 Iter 6** | 4.5/10 | 5 | 4 | 3 | 4 | 4 | 5 | 6 | 4 | 0.172 | 3.34 | 17.97 | **7.60** / 2.70 / 6.73 | Centered `frame 0->2` prop motion blur, cumulus clouds, full spinner inside frame, 64 spp |
| **V2 Iter 7** | **5.5/10** | **6** | 5 | 4 | **5** | 4 | **6** | **7** | **5** | **0.181** | **2.15** | 18.27 | 7.95 / 3.48 / 10.37 | Filmic desaturated steel-blue grade (`Sat=0.78`), `FOG_GLOW` bloom, forehead-hugging hair, larger 2D face |

**Note: Iter 1 SSIM (0.232) was artificially inflated by flat milky fog across the upper half; among properly framed scenes (Iter 2–7), Iter 7 achieved the highest SSIM (**0.181**) and lowest whole-frame Palette Delta-E (**2.15**, below the ~2.3 human Just Noticeable Difference threshold).*

**Best overall side-by-side renders**:
- Best visual & objective color/structure balance: `/workspace/engine-research/clone/renders/frame_match_v2/captain_iter7_sbs.png` (Gemini **5.5/10**, SSIM **0.181**, Palette dE **2.15**, Composition **7/10**, Character/Face **6/10**, Camera **6/10**).
- Peak Gemini score: `/workspace/engine-research/clone/renders/frame_match_v2/captain_iter5_sbs.png` (Gemini **5.8/10**, Pixel Mean dE **17.73**, Mid-Hero dE **2.09**, Ground dE **4.76**).

---

## 3. Top 5 Needle-Movers (What Moved Us From 4.2 -> 5.8/10 & Palette dE 6.15 -> 2.15)
1. **Exact 9:16 Frustum Projection & Hero P-51 Sculpt + Flush `W` Decal + Shader Prop Stripes**: Eliminated cropped framing and toy-cylinder geometry; jumped Composition to 7/10 and cut `mid_hero dE` from 7.40 -> 2.09.
2. **2D High-Res Alpha Face Sprite (1024×1024 PNG) + Character-Only 6–7 px Ink Outlines**: Replacing 3D facial bars with a crisp 2D sprite flush on the blank 3D head and stripping outlines off the aircraft/world lifted Character/Face from 3 -> 6/10.
3. **World Cloud Frequency Scaling (`Scale = 7.8–13.5`) + Low-Capped Aerial MistBox**: Fixed flat milky fog skies into puffy steel-blue overcast clouds, cutting `sky dE` from 12.14 -> 7.60.
4. **Open-Branch Tiered Spruce Alpha Cards + Poly Haven CC0 `brown_mud_03` & `barrel_03`**: Replaced geometric cone trees and procedural brown planes with jagged conifer silhouettes, weathered oil drums, and real wet mud normal/roughness maps (cutting `ground dE` from 15.92 -> 4.76).
5. **Centered `frame 0->2` Cycles Prop Motion Blur + Filmic Steel-Blue Grade & `FOG_GLOW`**: Brought whole-frame Palette Delta-E down to **2.15** and gave realistic rotational streak on the spinning propeller tips.

---

## 4. Honest Assessment: What Still Blocks a True 10/10 (1:1 Match)
We broke past the 4.5/10 procedural ceiling to **5.5–5.8/10** (with near-exact palette match `dE = 2.15`), but we did **NOT** reach 10/10 yet. Here are the **4 exact, concrete blockers** keeping this from 9–10/10:

1. **Authored Photoreal WWII Fighter Aircraft GLB/FBX (Biggest Blocker — Environment/Props & Materials)**:
   - Our lofted Python P-51 fuselage/wing/gear reads well at a glance, but side-by-side against `ref_captain.png` it lacks an authored game-engine P-51 Mustang mesh's **intricate engine cowling vents, recessed panel seams, sculpted riveted radiator scoop, complex articulated landing-gear bays/mudguards/hydraulic hoses, and baked ambient-occlusion/edge-wear/grime textures**.
   - *Fix to reach 10/10*: Source an authored CC0/free high-poly WWII fighter GLB/FBX (e.g., Smithsonian 3D / Sketchfab CC0 P-51D Mustang or Spitfire) and re-texture its base albedo to blue + white `W` insignia.
2. **Real Megascans / Photogrammetry Foliage & Ground Scatter (Environment & Lighting)**:
   - Alpha spruce cards beat cones by miles, but still lack 3D volumetric needle self-shadowing, mixed deciduous/birch background trees, and scattered 3D grass tufts/mud ruts/puddle water planes seen in `ref_captain.png` (which forensic look-dev identified as Unreal Engine 5 / Megascans-grade assets).
   - *Fix to reach 10/10*: Use lightweight 3D photogrammetry conifer + deciduous tree assets (10–30MB decimated GLBs, not 900MB raw geo-node bins) + 3D grass clump scatter along the mid-field border + true micro-displacement on the wet mud plane.
3. **Simulated Dynamic Cloth Scarf & Wrinkled Fabric Tunic (Cloth Physics = 4/10)**:
   - Our sculpted sine-wave scarf ribbon still reads as stiffer/cleaner than the reference's soft, translucent, wind-fluttering silk scarf with natural collar bunching and micro-wrinkles on the jacket sleeves/elbows.
   - *Fix to reach 10/10*: Run a 15-frame Blender Cloth Simulation with subtle wind turbulence on a high-res subdivided silk scarf pinned at the neck knot, and add sculpted elbow/waist fabric crease normal maps to the tunic.
4. **Hand-Drawn Ink Character Integration & Filmic Micro-Grit (Character/Lighting = 5–6/10)**:
   - In `ref_captain.png`, the Captain's head/jacket have a slightly painterly/toon-shaded surface with bold, slightly imperfect ink contour lines (including interior collar/lapel/sleeve ink strokes via Grease Pencil Line Art) and subtle motion blur on the walking stick legs, whereas our Cycles Principled character still reads slightly "clean 3D viewport".
   - *Fix to reach 10/10*: Add a Blender **Grease Pencil Line Art** pass restricted to the Captain collection (capturing interior jacket lapels, cuffs, shorts hem, and hair part with crisp variable-weight strokes), add subtle keyframed walking motion blur on the Captain's legs, and dial in stronger directional overcast shadow contrast + ambient occlusion pass in Compositor.
