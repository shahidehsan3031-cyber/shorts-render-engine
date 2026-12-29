# Handoff: realistic 3D Shorts engine

Start here if you are continuing this project in Grok Build. The project previously lived on a Linux machine under \`/workspace/engine-research/\`; older documents still mention those paths.

## Goal

Recreate PulpSnip's Short [RmxkjitYDWY](https://www.youtube.com/shorts/RmxkjitYDWY) ("He Put 6 Bazookas on a Paper Plane", 74.1 s) **frame by frame, 1:1**. Only **10/10** counts. The owner cares about ultra-HD visuals: convincing physics and gravity, real contact, and characters that move like humans, with clothes and hair that also respond to gravity. Build the scenes yourself; use the reference frames only for comparison.

See [docs/LINKS.md](docs/LINKS.md) for channels, communities, reference videos, tools and assets, and [docs/QA_LOG.md](docs/QA_LOG.md) for the owner's earlier questions and decisions.

## Standing rules

- **Never use CB's free Lite kit for characters.** Its NPCs are basic 2D puppets. Use high-quality 3D characters.
- **Free tools only.** No paid subscriptions, add-ons or cloud GPUs.
- **Match still frames before rendering any video.**
- **Add every mistake as a rule** in [docs/RULES.md](docs/RULES.md), as Mistake / Why / Rule for next time. Read that file before starting.
- Cap iteration rounds to a few tries to save usage. Render on the owner's laptop when it is available.
- License restrictions for an EU user: don't use Hunyuan3D 2.1, HY-Motion 1.0, GVHMR, AMASS or Ubisoft CHORD. See [docs/TOOLS.md](docs/TOOLS.md).
- Keep API keys in environment variables. Never commit secrets.

## Repository layout

| Path | Contents |
|---|---|
| \`docs/\` | Channel research ([report.md](docs/report.md)), [prompts.md](docs/prompts.md), tools, rules, and frame-match reports |
| \`skill/\` | Reusable skill, starting at [skill/SKILL.md](skill/SKILL.md). Some of its copies predate v3; \`docs/\` has the newer rules and reports |
| \`scripts/\` | Base NPC builder, props, and the first frame-matching scripts |
| \`scripts/v2/\` | v2 captain scene, texture generators and evaluator |
| \`scripts/v3/\` | Latest completed captain scene: \`match_captain_v3.py\`, \`eval_v3.py\`, \`gen_assets_v3.py\` |
| \`reference/\` | Reference frames, comparisons, shot list and saved scorecards |
| \`assets_v3/aircraft/\` | MIT-licensed P-51 Mustang and its license |
| \`scripts_v3/\` | Copy of the latest v3 scripts at the path used by the existing GitHub workflow |
| \`.github/workflows/\` | Existing manual GitHub Actions render workflow; left unchanged |

Edit \`scripts/v3/\` for laptop work. If you also use GitHub Actions, copy the updated files to \`scripts_v3/\`.

## Layered NPCs

Use one blank, white-headed, rigged 3D base body. Add swappable layers on top: a crisp 2D alpha face decal, hair or headgear, separate clothing meshes, a scarf, and accessories. Make crowds by copying the base and varying layers and animation timing.

\`scripts/npc_builder.py\` implements this with \`create_base_npc\` and \`apply_npc_layers\`. The current captain is built directly in \`scripts/v3/match_captain_v3.py\`; when improving it, keep the result reusable as layers. Faces should be 2D sprites, not extruded 3D features. The owner wants real gravity on clothes: use Blender Cloth with collisions for loose pieces such as the scarf.

The workflow is to build geometry and animation in code and use real CC0 photo textures from Poly Haven.

## Look-dev findings

Full measurements are in [docs/LOOKDEV.md](docs/LOOKDEV.md).

- **World:** near-photoreal. Scanned-style PBR materials, overcast ~6500 K global illumination, aerial haze, muddy ground, dense conifers, and weathered riveted aircraft. The idea that PulpSnip uses Unreal Engine 5 is unverified.
- **Characters:** hybrid. A soft, rounded 3D body and head, a crisp 2D face sprite, realistic fabric and other costume materials, and a thick dark navy outline (about 6–7 px at 540×960) around the whole character. Never outline the world or vehicles.
- **Captain colors:** cool, desaturated steel-blue palette. Shadows around \`#222f40\`, midtones \`#63727d\`, highlights \`#b4cbdf\`. The captain wears a navy double-breasted coat with white buttons and white cuffs and a light blue silk scarf, in front of a blue P-51.
- Some earlier look-dev notes recommend adding blur to match the reference. The owner's correction below overrides that.

## Current best scores

| Frame | Judge | SSIM | Palette ΔE | Sky ΔE |
|---|---:|---:|---:|---:|
| **v3 iteration 6** (latest best captain) | **4.5/10** | **0.238** | **7.50** | **14.46** |
| v2 iteration 7 (best v2 balance) | 5.5/10 | 0.181 | 2.15 | 7.95 |
| v2 iteration 5 (highest v2 judge score) | 5.8/10 | 0.151 | 3.01 | 8.10 |

v3 iteration 6 has the best structure and ground color (ground ΔE 2.71) so far, but v2 had a closer overall palette. The judge's scores vary between runs, and v3 used a fallback Gemini model after rate limits, so compare the side-by-side images yourself too.

- [v3 iteration 6](reference/comparisons/v3_captain_iter6_sbs.png)
- [v2 iteration 7](reference/comparisons/v2_best_iter7_sbs.png)
- [v2 iteration 5](reference/comparisons/v2_peak_judge_iter5_sbs.png)

A drop in early v3 scores was not caused by GitHub Actions: Blender 5.3 changed the compositor API, and the color grade was silently skipped. v3 iteration 6 fixed that with RGBA \`ShaderNodeMix\` nodes.

## Owner's latest feedback

Our character **looks plastic**:

- The coat has no visible fabric texture. Add woven cloth, soft fabric shading (sheen), and wrinkles.
- The outline is too thin. The reference has a thick dark outline around the character's entire silhouette.
- The lighting is flat. Use soft, directional light and contact shadows that integrate the character into the scene.
- The head is too boxy. The reference head and hair are softer and rounder, with a bigger face.

The softness in our old reference frame came from a **low-quality grab**. It is not the original style. **Do not imitate that blur** or add general blur or grain to hide differences.

## Open to-dos

1. Download the Short at the highest available quality and extract sharp, still reference frames. Keep the old frames for historical comparisons and record a new baseline for any new reference.
2. Fix the plastic look: fabric, thick silhouette outline, lighting, and rounded head and hair. Render a new captain still and compare it side by side.
3. Darken the pale grey sky to match the deeper steel-blue sky, and bring the overall palette back toward v2's color match.
4. Add wear and grime to the aircraft, keep the "W" emblem visible, and improve the landing gear.
5. Make the scarf wider and give it a billowing upward-right flutter; improve sleeve and shoulder seams.
6. Once the captain frame is 10/10, match the hangar, flight and explosion frames. The explosion still needs convincing fire and smoke.
7. Optional: try Grove or another free tree generator for the treeline. Megascans is not needed; Epic sign-up was blocked by a captcha, and Poly Haven is enough.
8. Only after the stills match, render and check the full video.
9. A separate v4 round was running when this handoff was written. Check for \`docs/FRAME_MATCH_V4.md\`; if it is absent, look for newer v4 work on the laptop before starting. Add the owner's latest feedback to \`docs/RULES.md\` if the v4 round hasn't already done so.

## Render on the Windows laptop

The laptop runs Windows 11 with an AMD Radeon RX 6550M (4 GB VRAM) and 16 GB RAM. Blender is installed at \`C:\Program Files\Blender Foundation\Blender 5.3\blender.exe\`. There is no NVIDIA CUDA.

Run these commands in **PowerShell** from the repository root. Python 3 and Pillow/NumPy are needed for asset generation and scoring.

\`\`\`powershell
py -m pip install -r requirements.txt
py scripts/download_assets.py
py scripts/run.py scripts/v3/gen_assets_v3.py

$blender = "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe"
$render = Join-Path (Get-Location) "renders\frame_match_v3\captain_iter7.png"

& $blender --factory-startup -b --python-exit-code 1 --python scripts\run.py -- --hip scripts/v3/match_captain_v3.py $render
\`\`\`

- \`scripts/download_assets.py\` downloads the Poly Haven CC0 assets for v3 (about 160 MB) into \`render_workspace/\` and copies in the Mustang. Use \`--group legacy\` or \`--group all\` for other assets. The \`extra\` group contains very large trees (about 1.4 GB); avoid it on this GPU. All URLs are in \`scripts/assets_manifest.json\`.
- \`scripts/run.py\` redirects the original Linux paths to this checkout. Assets stay in \`render_workspace/\`; set \`RENDER_ROOT\` to use another folder. Running the original scripts directly still uses the old absolute paths.
- The original scene forces Cycles onto the CPU. The \`--hip\` option switches it to Cycles GPU rendering with AMD HIP. You can also select HIP manually in Blender under Edit → Preferences → System → Cycles Render Devices. This laptop wrapper has not yet been tested on the laptop.
- Remove \`--hip\` to fall back to CPU. If the GPU runs out of memory, reduce texture sizes or tree density, but keep conifer decimation at 0.16 or higher (rule 35).
- Use an absolute output path ending in \`.png\`. The default still is 540×960 at 48 samples, which is fine for matching tests.

## Score a frame

\`eval_v3.py\` needs the \`GEMINI_API_KEY\` environment variable for the Gemini visual judge.

\`\`\`powershell
$env:GEMINI_API_KEY = [Environment]::GetEnvironmentVariable("GEMINI_API_KEY", "User")
# If it isn't saved for your user, set it for this session without committing it anywhere:
# $env:GEMINI_API_KEY = Read-Host "Gemini API key"

py scripts/run.py scripts/v3/eval_v3.py $render 7
\`\`\`

The evaluator takes the rendered image and an iteration number, and compares against \`reference/ref_captain.png\` by default. It writes \`captain_iter7_sbs.png\` (reference on the left, our render on the right) and \`captain_iter7_score.json\` into \`render_workspace/renders/frame_match_v3/\`. To score against a newer, sharper reference, set \`$env:REFERENCE_FRAME\` to its path first; scores against a different reference are not directly comparable to the old ones.

Higher SSIM is better; lower ΔE is better. The JSON also contains the judge's overall score and its scores for character and face, costume, cloth, materials, lighting and grade, camera, composition, and environment.
