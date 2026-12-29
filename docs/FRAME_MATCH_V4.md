# Frame Match V4 — CAPTAIN (PulpSnip RmxkjitYDWY), rendered on the owner's laptop

## Setup
- Laptop LAPTOP-F0TMG517 (Windows 11, RX 6550M 4 GB), Blender 5.3.1 at `C:\Program Files\Blender Foundation\Blender 5.3\blender.exe`.
- Work folder: `C:\Users\shahi\ShortsEngine\` (CopyFromBox can only write inside the user's home folder, not `C:\ShortsEngine\`).
- **Cycles HIP worked** on the RX 6550M (discrete card only; integrated Radeon left off). Render time per frame: iter1 13.1 s, iter2 13.9 s, iter3 10.8 s (about 31–35 s wall time per run including Blender startup, scene build and cloth). 540x960, 48 samples.
- Owner correction applied: no blur, grain or compression added. Renders stay crisp.

## Better reference
- yt-dlp on the laptop downloaded the 1440x2560 60fps AV1 stream (format 400, 6.7 Mbps) of RmxkjitYDWY.
- Same captain shot ("OUT LAUGHING"), sharpest still moment: t ≈ 14.97 s. Saved as `renders/frame_match_v4/ref_captain_hq_1440.png`, and Lanczos-downscaled to 540x960 as `renders/frame_match_v4/ref_captain_hq.png`.
- `scripts_v4/eval_v4.py` = eval_v3.py pointed at the HQ reference and the v4 output folder. Same framing as the old ref (pixel diff 4.5/255 at equal size), just sharper.

## Scores (all against the HQ reference, Gemini critic)
| Frame | Gemini | SSIM | Palette dE | Pixel dE | Sky dE | Mid dE | Ground dE |
|---|---:|---:|---:|---:|---:|---:|---:|
| v3 iter6 (baseline) | 4.5 | 0.240 | 8.89 | 20.64 | 16.47 | 7.11 | 3.06 |
| v4 iter1 | 4.2 | **0.257** | 7.45 | 19.14 | 11.82 | 7.34 | 4.56 |
| v4 iter2 | 4.5 | 0.247 | 6.39 | 18.52 | 9.85 | 6.40 | 4.56 |
| v4 iter3 | 4.5 | 0.226 | **1.08** | **17.02** | **4.59** | **1.86** | 4.02 |

Same frames against the OLD reference (objective metrics only): iter6 SSIM 0.238 / pal 7.50 / sky 14.46; iter1 0.256 / 6.04 / 9.82; iter2 0.247 / 5.01 / 7.93; iter3 0.221 / 1.86 / 5.83.

## Changes
- iter1: procedural woven-cloth shader on tunic, shorts, scarf (thread grid + wrinkle bump + sheen); silhouette outline x2.1 and Line Art x1.35; head bevel 0.14 -> 0.21; face sprite 0.42 -> 0.475; hair slightly fuller; scarf wider; plane wear stronger; sky ramp darker; sun 0.14 -> 0.9 with 35° angle for contact shadows.
- iter2: weave scale fixed (1100/m was sub-pixel, now 150/m); outline x3.0; head bevel 0.33; new laughing face sprite (angry brows, closed eyes, teeth); darker coat blue; wings painted navy; sky bluer.
- iter3: outline x3.8, Line Art x1.7; weave 95/m with stronger albedo contrast; coat darker; sky deeper + compositor saturation 0.78 -> 1.05; simulated hanging scarf tail replaced by an authored diagonal draped scarf band.

## Result
- Best palette/colour match ever: iter3 palette dE 1.08, sky dE 4.59 (v3: 8.89 / 16.47 on HQ ref).
- Best SSIM: iter1 0.257 (v3 iter6 0.240).
- Gemini stays at 4.5/10. Plastic look reduced (coat now darker, ribbed/woven, thicker outline) but not solved.
- Side-by-sides: `renders/frame_match_v4/captain_iter3_sbs.png` (best colour), `captain_iter1_sbs.png` (best SSIM), `v3_iter6_vs_hqref_sbs.png` (baseline on HQ ref). Character crops: `crop_chars_iter3.png`, `crop_coat_iter3.png`.

## Still blocking 10/10
1. Coat still reads smoother than the reference: weave is visible only as faint ribbing; needs a real woven albedo/normal texture (scanned fabric, CC0) and sculpted fold wrinkles, plus pockets/lapel detail.
2. Outline is thicker but still thinner than the reference's heavy black contour; interior lines are weak.
3. Head is rounder but the hair silhouette and face drawing still differ (brows too angry, mouth shape).
4. Scarf: diagonal now, but flat and narrow compared with the reference's folded, knotted light scarf.
5. Plane: nose/cowling still reads silver-grey, fuselage less saturated than the reference blue, W emblem not visible.
6. Shadows: character still lacks the soft contact shadow and form shading of the reference.
7. Ground dE rose from 3.06 to ~4.0; foreground mud differs in texture.
