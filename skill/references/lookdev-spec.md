# Forensic Look-Dev Breakdown — PulpSnip `RmxkjitYDWY`

Generated from quantitative Python pixel forensics (luminance histograms, Lab/RGB tonal sampling, HSV saturation, corner vignette, 5-band Laplacian DOF sharpness, 2D FFT radial frequency spectrum, outline stroke px width) + Gemini 3 Flash visual look-dev audit across all 4 reference frames (`ref_hangar.png`, `ref_captain.png`, `ref_flight.png`, `ref_explosion.png`).

## Executive Pipeline Verdict (Photoreal World + Hybrid Characters)

- **World vs Characters**: The **WORLD is near-photorealistic** (game-engine / Megascans / Poly Haven-grade photoscanned PBR environments: weathered wooden planks, muddy gravel airstrip, dense conifer treeline, riveted & chipped WWII aircraft metal, atmospheric aerial perspective, real overcast GI and shallow DOF). The **CHARACTERS are stylized hybrids**: a simple 3D rounded-cube blank head + stick-figure black legs with a **flat 2D crisp alpha face sprite** and **thick dark ink outlines (5–7 px at 540×960)**, layered with **realistic PBR costume pieces** (fabric double-breasted tunic with buttons/belt, silky flowing scarf, stitched leather aviator helmet, brass/glass goggles, sculpted white gloves).
- **Likely Original Asset/Render Provenance**:
  - **engine**: Unreal Engine 5 (Lumen for GI, Nanite for environment).
  - **workflow**: Blender for character animation/rigging. Megascans for world-building. After Effects for compositing and ink-line post-process.

- **Core Rule for 1:1 Frame Matching**: **NEVER** put thick cartoon ink outlines on the world, ground, trees, or aircraft. Keep the environment and hero vehicles photorealistic PBR with real scan/image textures, aerial haze, and real camera DOF, while applying crisp 2D face sprites + 6 px dark ink outlines + stylized silhouette **exclusively** to the hybrid characters.

---

## Frame: `HANGAR` (`ref_hangar.png`, 540×960)

### Quantitative Pixel Forensics
- **Luminance Percentiles (0–255)**: p01=3.3, p05=17.3 (shadow floor), p25=65.2, p50=139.4 (median), p75=171.9, p95=208.8, p99=244.9
- **Tonal Palette & Warm/Cool Split (R−B)**:
  - Shadows (bottom 20%): `#281b11` RGB(40.4, 27.5, 17.4) | R−B = `23`
  - Midtones (35–65%): `#9c835f` RGB(156.1, 131.3, 95.2) | R−B = `60.9`
  - Highlights (top 15%): `#decdb1` RGB(222.5, 205.7, 177.8) | R−B = `44.7`
- **HSV Saturation**: mean=0.397, p75=0.475, p95=0.824
- **Vignette (Corner/Center Lum Ratio)**: 0.767 (center=117, corners=89.8)
- **DOF Focus Profile (Laplacian Variance by Vertical Band)**: top=221.6, upper=440.7, **mid=1284.1**, lower=1296.3, bottom=692
- **2D FFT Grain/Sharpening**: high/mid frequency ratio = `0.0367` (clean digital render, minimal film grain)

### Visual Look-Dev Spec (9 Axes)
- **world_vs_character_style**: Photoreal Megascans environment vs. hybrid character. Character features 2D face sprite on 3D body with thick ink outlines.
- **textures_and_assets**: 4K Megascans wood planks and foliage. Character uses low-res flat textures with PBR leather helmet and brass goggles.
- **depth_and_atmosphere**: Shallow DOF (f/2.8). Focus on character. Background trees exhibit light aerial haze and heavy bokeh.
- **pbr_materials**: Leather: R 0.6, M 0.0; Brass: R 0.2, M 1.0; Wood: R 0.8, M 0.0; Skin: R 0.5 (flat).
- **color_grade_post**: Warm highlight tint, crushed shadows, high S-curve contrast, subtle bloom on overhead lamp.
- **lighting**: Key at 2 o'clock (5000K), cool sky fill, warm bounce from wooden floor.
- **outlines**: Character and goggles only. 3px width. Pure black, non-reactive to light.
- **motion_blur**: Subtle camera shake blur on foreground struts.
- **camera**: 35mm focal length, 1.2m height, slight upward tilt.

---

## Frame: `CAPTAIN` (`ref_captain.png`, 540×960)

### Quantitative Pixel Forensics
- **Luminance Percentiles (0–255)**: p01=6.2, p05=33.3 (shadow floor), p25=70.9, p50=104.1 (median), p75=176.1, p95=200.6, p99=232.9
- **Tonal Palette & Warm/Cool Split (R−B)**:
  - Shadows (bottom 20%): `#222f40` RGB(34.9, 47.1, 64.5) | R−B = `-29.6`
  - Midtones (35–65%): `#63727d` RGB(99.9, 114.4, 125.6) | R−B = `-25.7`
  - Highlights (top 15%): `#b4cbdf` RGB(180.1, 203.5, 223.8) | R−B = `-43.8`
- **HSV Saturation**: mean=0.265, p75=0.333, p95=0.725
- **Vignette (Corner/Center Lum Ratio)**: 1.186 (center=104.3, corners=123.7)
- **DOF Focus Profile (Laplacian Variance by Vertical Band)**: top=3.5, upper=204.1, **mid=717.4**, lower=595.3, bottom=180.8
- **2D FFT Grain/Sharpening**: high/mid frequency ratio = `0.0315` (clean digital render, minimal film grain)

### Visual Look-Dev Spec (9 Axes)
- **world_vs_character_style**: Realistic PBR aircraft and ground vs. stylized 'bobble-head' character. High contrast in texel density.
- **textures_and_assets**: Unreal Engine landscape textures. Aircraft features high-res rivet decals and weathered paint scratches.
- **depth_and_atmosphere**: Extreme background blur. Focus plane at 2m. Low-lying ground fog visible near tires.
- **pbr_materials**: Blue Fabric: R 0.9, M 0.0; Chrome: R 0.05, M 1.0; Rubber: R 0.85, M 0.0.
- **color_grade_post**: Cool/Blue bias. Desaturated mids. Heavy vignette and film grain.
- **lighting**: Overcast diffuse lighting (6500K). Soft top-down fill. No harsh rim.
- **outlines**: Character body and head. 4px width. Dark navy tint.
- **motion_blur**: High rotational blur on propeller blades.
- **camera**: 50mm focal length, 1.6m height, neutral pitch.

---

## Frame: `FLIGHT` (`ref_flight.png`, 540×960)

### Quantitative Pixel Forensics
- **Luminance Percentiles (0–255)**: p01=12.6, p05=24.3 (shadow floor), p25=56.4, p50=121.3 (median), p75=158.8, p95=167.1, p99=186.9
- **Tonal Palette & Warm/Cool Split (R−B)**:
  - Shadows (bottom 20%): `#082421` RGB(9, 36.7, 33.2) | R−B = `-24.2`
  - Midtones (35–65%): `#5e8480` RGB(94.5, 132.6, 128.7) | R−B = `-34.3`
  - Highlights (top 15%): `#89b4b7` RGB(137.9, 180.7, 183.3) | R−B = `-45.4`
- **HSV Saturation**: mean=0.411, p75=0.478, p95=0.965
- **Vignette (Corner/Center Lum Ratio)**: 1.233 (center=89.6, corners=110.6)
- **DOF Focus Profile (Laplacian Variance by Vertical Band)**: top=0.2, upper=121.3, **mid=807.8**, lower=393.2, bottom=194.5
- **2D FFT Grain/Sharpening**: high/mid frequency ratio = `0.0353` (clean digital render, minimal film grain)

### Visual Look-Dev Spec (9 Axes)
- **world_vs_character_style**: Kinetic action style. Realistic weathered plane model ('Paper Kite') carrying stylized pilot.
- **textures_and_assets**: Custom painted metal textures with rust/leak decals. Low-poly distant forest assets.
- **depth_and_atmosphere**: Heavy aerial perspective. Distant mountains obscured by teal-tinted haze.
- **pbr_materials**: Painted Metal: R 0.4, M 0.7; Glass: R 0.1, M 0.0; Scarf: R 0.95, M 0.0.
- **color_grade_post**: Teal and Orange grade. High saturation in greens. Sharpness filter applied.
- **lighting**: Direct sun at 10 o'clock (6000K). High-contrast harsh shadows on fuselage.
- **outlines**: Pilot and cockpit rim. 2px width. Light-reactive (thins in highlights).
- **motion_blur**: Strong directional blur on wings and passing environment.
- **camera**: 24mm wide-angle, 45-degree roll, low-angle tracking shot.

---

## Frame: `EXPLOSION` (`ref_explosion.png`, 608×1080)

### Quantitative Pixel Forensics
- **Luminance Percentiles (0–255)**: p01=2.6, p05=111.2 (shadow floor), p25=135.7, p50=155.7 (median), p75=169.4, p95=192.4, p99=250.4
- **Tonal Palette & Warm/Cool Split (R−B)**:
  - Shadows (bottom 20%): `#677076` RGB(103.2, 112.9, 118.8) | R−B = `-15.6`
  - Midtones (35–65%): `#989b9d` RGB(152.7, 155.6, 157.5) | R−B = `-4.8`
  - Highlights (top 15%): `#c8beb0` RGB(200.7, 190.8, 176.1) | R−B = `24.6`
- **HSV Saturation**: mean=0.099, p75=0.118, p95=0.286
- **Vignette (Corner/Center Lum Ratio)**: 0.913 (center=152.3, corners=139.1)
- **DOF Focus Profile (Laplacian Variance by Vertical Band)**: top=0.5, upper=10.6, **mid=90.7**, lower=1314.8, bottom=719.4
- **2D FFT Grain/Sharpening**: high/mid frequency ratio = `0.1163` (elevated high-freq texture/debris detail)

### Visual Look-Dev Spec (9 Axes)
- **world_vs_character_style**: Abstract tactical view. Realistic volumetric fire/smoke vs. simplified geometric world.
- **textures_and_assets**: Tiled road texture. Sprite-based smoke particles. Emissive missile trail.
- **depth_and_atmosphere**: Uniform Z-depth fog. Visibility limited to 50m. High density haze.
- **pbr_materials**: Fire: Emissive 15.0; Smoke: R 1.0, M 0.0; Road: R 0.7, M 0.0.
- **color_grade_post**: Muted palette. High bloom on emissive sources. Halation on fire edges.
- **lighting**: Global illumination from sky + point light from missile exhaust (3000K).
- **outlines**: None visible. Style shifts to pure VFX/Atmospheric focus.
- **motion_blur**: Missile streak blur. Static environment.
- **camera**: 85mm telephoto, top-down 90-degree pitch, high altitude.

---

## Exact Engineering Spec for `CAPTAIN` 1:1 Frame Match

1. **Palette Targets (Sampled directly from `ref_captain.png`)**:
   - Sky top/clouds: `#9ebad3` → `#9ebdd8` (overcast puffy steel-blue HDRI, high-key)
   - Distant pine treeline: `#58747e` (cool blue-green atmospheric aerial haze)
   - Canvas tent (left bg): `#627b8e` | Oil drums (right bg): weathered dark gray-blue metal
   - Muddy airfield ground: far `#536466`, mid `#595c5f`, near `#4e4e4f` (cool desaturated wet gravel/mud PBR with real diffuse+rough+normal maps, NOT warm brown)
   - P-51 Mustang nose/fuselage: `#2a3d68` (royal navy blue painted metal with white rivets, exhaust soot, crisp white winged `W` insignia) | Spinner: `#324c77` + chrome specular `#8fafd2` + 2 white rings | Left silver wing: `#5e778f` to `#a0bad7` | Prop blades: `#45566f` with diagonal white tips
   - Captain hero: head `#eae9ea` (cool cream-white), hair `#101d25` (deep blue-black, swooped right wave), jacket `#1f497e` (cobalt navy double-breasted with 6 white buttons, white cuffs, black belt + silver buckle), scarf `#6582a6`–`#b6d0ed` (icy-blue/white silk with draped folds)
2. **Outlines**: **ONLY on the Captain** — 6–7 px dark blue-black (`#0d141c`) outline on head, hair, jacket, scarf, gloves, and stick legs. Zero cartoon outlines on plane, trees, tent, drums, or ground.
3. **Face Sprite**: High-res 1024×1024 PNG with alpha UV-mapped flush on the blank 3D head front: smooth upward-curved arched brows, smooth crescent laughing closed eyes, wide D-shaped laughing mouth with white top teeth bar and coral-pink tongue.
4. **DOF & Grade**: Focus locked on Captain (distance ~3.5m, f/2.8 feel so foreground mud at bottom 20% softens 3–4× like ref's 180.8 vs 717.4 Laplacian variance), AgX/Filmic + Compositor cool steel-blue split (shadows `#222f40`, lifted black floor p05 ≈ 33/255, highlights `#b4cbdf`, saturation ~0.26–0.32), plus subtle radial motion blur on the upper-right prop blade.
