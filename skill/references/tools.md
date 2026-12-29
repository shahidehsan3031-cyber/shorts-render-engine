# Tools & Tech Deep-Mine — Realistic 3D Shorts Engine (photoreal world + hybrid characters)

Compiled: Tue Dec 29, 2026 (Paris). Read-only research: nothing was signed up for, installed, or bought.
Scope: tools beyond YouTube and beyond the "Ricks Clips" niche that help an AI agent on a Linux box (no local CUDA; free GitHub Actions CPU runners or a cheap cloud GPU are OK) reach a 1:1 match with PulpSnip-style Shorts.

Target look (from `clone/LOOKDEV.md`): a near-photoreal world (photoscanned PBR, aerial haze, shallow DOF, film grade) plus hybrid characters (simple blank 3D body, flat 2D drawn face sprite, thick ink outlines **only** on characters, realistic PBR costume pieces: stitched leather helmet, brass goggles, fabric jacket, flowing scarf), with realistic motion and cloth.

Current state of the rebuild (read only): the captain frame scores **5.8/10** (`clone/renders/frame_match_v2/captain_iter5_score.json`). Weakest axes: cloth_physics 4, materials_textures 4, camera_lens 4. The box has Blender 4.3.2 (clone) and 4.5.17 LTS, 8 CPU cores, 15 GB RAM, no GPU. The GitHub Actions workflow renders Cycles on CPU with Blender 4.3.2.

Notes on the columns:
- **Last update** = the GitHub `pushed_at` date (UTC) unless another date is given.
- **Headless/agent** = whether a script or CLI can drive it without a GUI.
- Prices are only given where a page showed them.

---

## Top 10: adopt now (ordered by how much each moves us toward 1:1)

| # | Tool | Use it for | Why it moves the score |
|---|------|-----------|------------------------|
| 1 | **Poly Haven API + Megascans (free again since Nov 2026)** | Photoreal world: scanned trees, planks, mud, gravel, crates, barrels, leather/fabric/metal textures, overcast HDRIs | materials_textures (4) and environment are the biggest gaps. Rule 20 says primitives top out around 4.5/10. Both libraries are scanned, PBR and free. |
| 2 | **Blender 5.3.x (upgrade from 4.3/4.5)** | Native XPBD **Cloth Dynamics**/**Hair Dynamics** in Geometry Nodes, native 3D Gaussian splat import/render, compositor **effects stack + built-in Bloom**, EEVEE **Material Lighting** nodes for stylized shading | One free upgrade brings better cloth, splats, and a cleaner post stack. Runs headless on CPU. |
| 3 | **Character-only outlines: Blender Line Art (Collection source) or inverted hull; Three.js `OutlinePass.selectedObjects` / `ToonOutlinePassNode`** | Thick ink lines on characters and costume only, never on the world | LOOKDEV's core rule. Line Art can target one collection, so the world stays photoreal. |
| 4 | **2D face sprite system on the blank head** (alpha PNG faces + viseme/expression swaps, projected or UV-mapped onto the head front, camera-facing) | PulpSnip's signature flat drawn face with bold lines | character_model_face is 5. The critic says the lines are "too thin and clean". No off-the-shelf tool does this; it is a small in-house system (see §3). |
| 5 | **Rustle3D** (free, GPL-3.0, Linux, CLI `r3d` + MCP server) | Sew and drape real garments (jackets, coats, scarves) on **our own imported body**, then export glTF/USD/OBJ | Best agent-drivable clothing route that needs no CUDA. Imports GarmentCode patterns. Released v26.12.28 on Dec 28, 2026. |
| 6 | **Cloth Lab** (free, GPL-3.0, Blender 4.5+) + Blender cloth sewing | Free Simply-Cloth-style workflow inside Blender: patterns, sewing, pins, wind, wrinkles, presets | Costume layers and the scarf, scriptable through Blender operators in `-b` mode. |
| 7 | **Comfy Tatami** (Apache-2.0, released Dec 16, 2026) | Turn any generated or photo texture into 5 PBR maps (base color, normal, height, roughness, AO), tileable | Fixes "clean, digital" materials. Commercial use allowed, unlike Ubisoft CHORD (research-only). Needs a GPU (ComfyUI). |
| 8 | **TRELLIS.2 / Pixal3D via ComfyUI (MIT)** on a cheap cloud GPU | Image-to-3D hero props with PBR (WWII aircraft parts, tires, goggles) when no scanned asset exists | Props with real shape detail. ComfyUI's native integration (Aug 31, 2026) dropped the compiled CUDA extensions and runs on consumer GPUs. |
| 9 | **Look-dev finish: AgX (Blender/Three.js) + pmndrs postprocessing (DOF, bloom, grain, vignette) + N8AO + .cube LUTs** | Match the measured grade (shadows/mids/highlights, vignette 0.767, DOF by depth band) | lighting_grade 5 and camera_lens 4. All free, CPU/WebGL friendly. |
| 10 | **Motion: Mixamo (free, royalty-free incl. films) + Mwni retargeting; NVIDIA Kimodo/ARDY for text-to-motion; FlowHMR for video-to-mocap** | Human-like body motion, then foot-lock with IK | Realistic motion. Avoid GVHMR for monetized videos (its license excludes entertainment animation) and HY-Motion (license excludes the EU). |


---

## 1. Clothing generation

### Ranked

| Rank | Tool | URL | License | Price | Last update | Headless / agent | Verdict |
|---|---|---|---|---|---|---|---|
| 1 | **Rustle3D** | https://github.com/jbm-home/rustle3d | GPL-3.0-or-later | Free, commercial OK | v26.12.28, Dec 28, 2026 | **Yes**: `r3d new/run/simulate/render` CLI and `r3d mcp` MCP server; Linux build | **Use for sewn, draped garments on our own blank body.** Real-time XPBD drape on the GPU through Vulkan on Linux, layered garments, fabric presets (cotton, denim, silk, wool), walking avatar or BVH motion, import your own avatar (OBJ/glTF), export glTF/GLB, USD, OBJ. Imports GarmentCode, DXF, Seamly2D patterns. Very new and small (14 stars), so test it before relying on it. |
| 2 | **GarmentCode / pygarment** | https://github.com/maria-korosteleva/GarmentCode | MIT | Free | Dec 22, 2026 | Yes (Python library, `pip install pygarment`) | **Use to generate parametric sewing patterns by code** (shirts, jackets, skirts) fitted to body measurements. Draping uses its NVIDIA Warp fork (https://github.com/maria-korosteleva/NvidiaWarp-GarmentCode, last push Sep 2024), which is CUDA. Pattern step runs on CPU; drape elsewhere (Rustle3D imports GarmentCode patterns) or on a cloud GPU. |
| 3 | **Cloth Lab (SLOHERO)** | https://slohero.com/tools/blender/en/ | GPL-3.0-or-later | Free | v0.8.1 (English UI) | Blender add-on; operators callable from `blender -b` Python (not tested here) | **Use for cloth setup inside Blender**: 15 panels, patterns, sewing, pins, wind, wrinkles, 9 fabric presets. Its authors say it re-implements the Simply Cloth Studio 2.0 workflow for free. Linux not separately tested by the author. |
| 4 | **Blender 5.3 XPBD Solver + Cloth Dynamics / Hair Dynamics** | https://docs.blender.org/manual/en/latest/modeling/geometry_nodes/simulation/cloth_dynamics.html | GPL (Blender) | Free | Blender 5.3 released Nov 10, 2026 | Yes (Geometry Nodes via Python) | **Use for scarves, coat tails, hair cards** natively. Experimental; **no self-collision yet**; has tearing. Needs Blender 5.3. |
| 5 | **Blender classic Cloth modifier + sewing springs** | built in | GPL | Free | current | Yes | Already used in the clone (Rules 7, 9). Reliable on CPU. Keep as the fallback. |
| 6 | **Garment Tool** | https://bartoszstyperek.gumroad.com/l/GarmentTool | Commercial | **$35+** | Video for Blender 5.2+ dated Dec 2026 | Blender add-on (GUI-first) | Marvelous-Designer-like patterns in Blender; supports Blender cloth, Geometry Nodes cloth and a Style3D GPU solver; stitches, buttons, decals. Paid, so only if free routes fail. |
| 7 | **Simply Cloth Studio 3** | https://superhivemarket.com/products/simply-cloth/ | Commercial | Paid (price not captured) | v3.1.0, Dec 14, 2026 (Blender 5.3+) | GUI add-on | Curve patterns, sewing, Blender XPBD solver, "NeDO neural cloth solver" in 3.1. Paid; Cloth Lab covers much of it for free. |
| 8 | **Marvelous Designer / CLO** | https://www.marvelousdesigner.com/pricing | Commercial | **$39/month** or $280/yr ($224 promo until Dec 31, 2026) | MD 2026.1 (Aug 2026) | Python API exists (https://developer.marvelousdesigner.com/python.html) | **Mac and Windows only**, so it does not run on the Linux box. Not recommended. |
| 9 | **ChatGarment** (CVPR 2025) | https://github.com/biansy000/ChatGarment | Apache-2.0 | Free | Aug 7, 2025 | CLI scripts; GPU (VLM) | Text or image to GarmentCode patterns. Research-grade; needs a GPU. |
| 10 | **AIpparel** (CVPR 2025) | https://github.com/georgeNakayama/AIpparel-Code | MIT | Free | Jul 6, 2025 | GPU; weights about 27 GB | Image/text to sewing pattern spec. Heavy. A ComfyUI wrapper exists: https://github.com/rayven/ComfyUI-GarmentPattern (MIT, Nov 25, 2026). |
| 11 | **SewFormer** | https://github.com/sail-sg/sewformer | No license listed | Free | Dec 28, 2023 | GPU | Older image-to-pattern research. Superseded. |
| – | **DressWild** (Feb 18, 2026) | https://arxiv.org/abs/2602.16502 | Paper only | – | 2026 | – | Pose-agnostic sewing patterns from in-the-wild images. Watch for code. |

### Three.js cloth and secondary motion

| Rank | Tool | URL | License | Last update | Verdict |
|---|---|---|---|---|---|
| 1 | **Open Cloth Sim** | https://github.com/ig-shadow-walker/openClothSim | Apache-2.0 | Dec 27, 2026 | **Use for character clothing in Three.js**: skirts, robes, capes, coats that hang, swing and collide with body and hands. Built from the garment's own mesh and skin weights; XPBD at 240 steps/s; max 640 handles; layers (cape over dress). Not on npm yet. Small project (49 stars). |
| 2 | **@pixiv/three-vrm-springbone** | https://github.com/pixiv/three-vrm | MIT | Dec 22, 2026 | **Use for the lag trick** (scarf ends, straps, hair) with colliders and angle limits. Matches what the reference creators fake. |
| 3 | **three.js WebGPU compute cloth example** | https://threejs.org/examples/webgpu_compute_cloth.html | MIT | active | GPU cloth in browser; needs WebGPU, which is awkward in headless CPU rendering. |
| 4 | **Yuru** | https://github.com/kwaa/yuru | MIT | Jul 29, 2026 | XPBD cloth for VRM/MMD characters, CPU worker backend. Early (2 stars). |
| 5 | **THREE-XPBD** | https://github.com/markeasting/THREE-XPBD | MIT | Oct 12, 2026 | General XPBD; cloth constraints not listed as done. |
| 6 | **Breeze** | https://github.com/holtsetio/breeze | MIT | Jun 11, 2025 | Verlet cloth on WebGPURenderer. Demo-level. |
| – | Rapier | https://github.com/dimforge/rapier | Apache-2.0 | Nov 1, 2026 | Rigid bodies and soft bodies; rapier.js repo archived and moved into the main repo. Not a garment solver. |

### GPU cloth (cloud GPU only)
- **Newton** (NVIDIA/Google DeepMind/Disney), https://github.com/newton-physics/newton, Apache-2.0, pushed Dec 29, 2026. Includes a Style3D cloth solver. CUDA.
- **Style3D Sim**, https://github.com/Style3D/style3d-sim, Apache-2.0 Python library, pushed Dec 29, 2026. Needs an NVIDIA GPU with CUDA 12.

### Layered / modular clothing (Shahid's theory)
The theory holds: one blank base body, with costume pieces as separate meshes parented or skinned to it. Practical route:
1. Model or drape each costume piece once (helmet, goggles, jacket, scarf) as its own mesh.
2. Shrinkwrap or skin it to the base body; swap pieces per NPC.
3. Simulate only loose parts (scarf, coat tails).
Tools that help: Rustle3D (drape on imported avatar), Cloth Lab, and for rigid pieces (helmet, goggles) plain modeling plus PBR leather/brass from Poly Haven (`brown_leather`, `fabric_leather_01/02`).

### Best clothing-generation route (verdict)
**Patterns by code → drape on our blank body → export glTF → simulate loose parts in the renderer.**
- Generate or pick a pattern: GarmentCode (MIT, CPU) or a Rustle3D template (shirt, hoodie, trousers…).
- Drape it on our own imported blank body in **Rustle3D** via `r3d simulate` (Linux, Vulkan, no CUDA), export GLB.
- In Blender, finish with Cloth Lab / Blender cloth for the scarf and coat tails, or in Three.js use **Open Cloth Sim** for coats and **spring bones** for scarf lag.
- Rigid costume pieces (leather helmet, brass goggles) are modeled, not simulated, and get PBR textures.
- Skip Marvelous Designer (no Linux, paid) and CUDA-only solvers unless a cloud GPU is rented.

---

## 2. Photoreal worlds by code

| Rank | Tool | URL | License | Price | Last update | Headless / agent | Verdict |
|---|---|---|---|---|---|---|---|
| 1 | **Poly Haven API** | https://polyhaven.com/our-api | Assets CC0; API free incl. commercial (since Jul 18, 2026) | Free | API repo pushed Dec 23, 2026 | **Yes**: plain HTTPS, asks for a User-Agent header | **Use first.** Checked live today: 522 models (20 trees incl. `fir_tree_01`, `pine_tree_01`, saplings; `barrel_03`, `old_military_crate`, `wooden_military_crate`, `metal_jerrycan`), 878 textures (planks, mud, gravel, `brown_leather`, `fabric_leather_*`, denim, metal plate), 1,088 HDRIs. No aircraft. |
| 2 | **Quixel Megascans on Fab** | https://quixel.com/news/update-megascans-are-going-free-again | Fab Standard License: commercial OK, no standalone redistribution | **Free again** (announced Nov 5, 2026; listings finished by Nov 12) | Nov 2026 | Needs an Epic/Fab login; community downloaders exist (e.g. https://github.com/Fobal/fab-downloader, GPL-3.0) | **Use for the scanned look** (bark, ground, rocks, decals, 23,000+ assets per https://digitalproduction.com/2026/11/13/quixel-megascans-free-again/). Downloading needs Shahid's Epic account, so ask him first. |
| 3 | **ambientCG API v3** | https://docs.ambientcg.com/api/v3/ | CC0 (https://docs.ambientcg.com/license/) | Free | active | Yes, GET only, no key needed for public files | Extra CC0 PBR materials and HDRIs. |
| 4 | **Blendkit (formerly BlenderKit)** | https://www.blendkit.com/docs/licenses/ | Royalty Free or CC0; commercial OK | Free plan + paid | 2026 | Add-on; API docs at https://github.com/BlenderKit/bk_client/blob/main/client/docs/API.md | Fill gaps (aircraft, props). Account needed for downloads. |
| 5 | **Comfy Tatami** | https://blog.comfy.org/p/comfy-tatami-open-weight-pbr-material | Apache-2.0 | Free | Dec 16, 2026 | ComfyUI (scriptable via its API); GPU | **Use to make PBR maps** from generated albedo images (e.g. the clone's generated fuselage/tire textures). No metalness map yet. |
| 6 | **TRELLIS.2** | https://github.com/microsoft/TRELLIS.2 | MIT | Free | Jul 10, 2026 | CLI/Python; NVIDIA GPU **24 GB+** per README; ComfyUI native since Aug 31, 2026 | Image-to-3D with full PBR. Cloud GPU. |
| 7 | **Pixal3D** (SIGGRAPH 2026) | https://github.com/TencentARC/Pixal3D | MIT | Free | Sep 1, 2026 | CLI; low-VRAM mode; multi-view since Sep 2026 | Built on TRELLIS.2 backbone; pixel-aligned. Cloud GPU. |
| 8 | **Blender 5.3 native Gaussian splats** | https://developer.blender.org/docs/release_notes/5.3/rendering/ | GPL | Free | Nov 10, 2026 | Yes | Import PLY/SPZ splats and render in EEVEE/Cycles next to meshes. Good for photoreal backdrops captured from photos. |
| 9 | **Spark (Three.js splats)** | https://github.com/sparkjsdev/spark | MIT | Free | Dec 25, 2026 | Browser/WebGL | Mix splats with Three.js meshes if the pipeline stays in Three.js. |
| 10 | **Procedural Terrains (Three.js)** | https://github.com/ZyFou/ProceduralTerrains | MIT | Free | Dec 21, 2026 | Browser | Ground/terrain and volumetric clouds; stylized-real. |
| – | Hunyuan3D 2.1 | https://github.com/Tencent-Hunyuan/Hunyuan3D-2.1 | Tencent community license: **"does not apply in the European Union, United Kingdom and South Korea"** | Free | Dec 23, 2026 | GPU (10 GB shape, 21 GB texture) | **Avoid**: Shahid is in France (EU). 3.x versions are hosted API only. |
| – | SAM 3D Objects | https://github.com/facebookresearch/sam-3d-objects | SAM License | Free | Jun 2, 2026 | GPU | Single-image object reconstruction; check license terms before commercial use. |
| – | TripoSR / SF3D | https://github.com/VAST-AI-Research/TripoSR | MIT / Stability community license | Free | Jun 4, 2026 / Jan 22, 2025 | GPU | Older, lower quality than TRELLIS.2. |
| – | Meshy API | https://docs.meshy.ai/api/pricing.md | Commercial | Needs Pro plan; 20–35 credits per generation | 2026 | REST API | Paid. |
| – | Tripo API | https://developers.tripo3d.ai/en/pricing | Commercial | Image-to-3D H3.5 $0.30–$0.40; image-to-splat $0.30 | 2026 | REST API | Paid, cheap per prop. |
| – | Ubisoft CHORD | https://github.com/ubisoft/ubisoft-laforge-chord | Research-only | Free | Dec 9, 2025 | GPU | Don't use for monetized output. |
| – | KIRI 3DGS Render | https://github.com/Kiri-Innovation/3dgs-render-blender-addon | GPL-2.0 | Free | Nov 11, 2026 | Add-on | Superseded for import by native Blender 5.3 splats; "support for 5.3 coming soon". |

Atmosphere and haze: keep Rule 4 (finite fog box, not world volume). Three.js option: `@takram/three-atmosphere` aerial perspective (https://github.com/takram-design-engineering/three-geospatial, MIT).

---

## 3. Characters, faces, outlines

### Base body
| Rank | Tool | URL | License | Price | Last update | Verdict |
|---|---|---|---|---|---|---|
| 1 | **In-house blank body** (current clone) | – | – | – | – | Keep. The reference body is simple and stylized; a realistic human base is not needed. |
| 2 | **MPFB (MakeHuman for Blender)** | https://github.com/makehumancommunity/mpfb2 | Code GPLv3, bundled assets CC0 | Free | Dec 29, 2026 | Only if a realistic human body is ever needed. Scriptable (https://github.com/makehumancommunity/mpfb2/blob/master/script_samples/index.md). |
| – | Ready Player Me | https://techcrunch.com/2025/12/19/netflix-acquires-gaming-avatar-maker-ready-player-me/ | – | – | – | **Shut down Jan 31, 2026** after the Netflix acquisition. |
| – | Human Generator | https://humgen3d.com/pricing | Commercial | Paid | – | Not needed. |
| – | VRoid Studio | https://vroid.com/en/studio/guidelines | Own terms | Free | – | Anime style; desktop GUI. |

### Rigging
| Tool | URL | License | Verdict |
|---|---|---|---|
| Mixamo auto-rigger | https://helpx.adobe.com/creative-cloud/faq/mixamo-faq.html | Free, royalty-free incl. films | Humanoids only; web upload, hard to automate. |
| UniRig (SIGGRAPH 2025) | https://github.com/VAST-AI-Research/UniRig | MIT | Auto skeleton + skinning; GPU (spconv/torch). Useful for generated props with parts. |
| AccuRIG | https://actorcore.reallusion.com/auto-rig/accurig | Free standalone | Windows/Mac GUI. |

### 2D face sprite on a 3D head
No dedicated product. Standard technique:
1. Draw or generate face PNGs with alpha (neutral, laugh, shout, blink, visemes).
2. Put them on a slightly offset curved plane in front of the head (shrinkwrap to the head) or project them onto the head UVs.
3. Use an unlit/emission material so lighting does not shade the drawing, and keep the thick outline around the head.
4. Swap the image per frame from the voice timings; hide swaps inside blinks.
Reference for the texture-on-object basics: https://oldetinkererstudio.com/how-to-use-a-2d-face-texture-on-a-3d-object-blender-4-3/ . The clone already generates `face_captain_laugh.png`.

### Outlines on selected objects only
| Rank | Tool | URL | Verdict |
|---|---|---|---|
| 1 | **Blender Line Art modifier** | https://docs.blender.org/manual/en/latest/grease_pencil/modifiers/generate/line_art.html | Source can be a **Collection**, so put characters in one collection. Controls contour/silhouette, crease, thickness (Line Radius). Works in headless renders. |
| 2 | **Inverted hull (Solidify)** | clone Rule 3 | Works in Cycles; follow Rule 3's node wiring. Apply only to character meshes. |
| 3 | **Three.js OutlinePass** | https://threejs.org/docs/pages/OutlinePass.html | `selectedObjects` array limits outlines to chosen objects. Edge-detect style, can look soft. |
| 4 | **Three.js ToonOutlinePassNode** | https://threejs.org/docs/pages/ToonOutlinePassNode.html | Only objects with MeshToonMaterial get outlined, so give only characters toon materials. |
| 5 | Goo Engine | https://github.com/dillongoostudios/goo-engine | Custom Blender build for NPR. Extra install; not needed now. |
| – | Blender NPR project | https://code.blender.org/2025/05/npr-project/ | Multi-stage (per-object) compositing design; watch. |

---

## 4. Motion

| Rank | Tool | URL | License | Price | Last update | Headless | Verdict |
|---|---|---|---|---|---|---|---|
| 1 | **Mixamo animations** | https://www.mixamo.com/ | Free, royalty-free for films | Free (Adobe ID) | – | Web UI | Large library of human motion. Manual download. |
| 2 | **Mwni Animation Retargeting** | https://github.com/Mwni/blender-animation-retargeting | none listed | Free | Aug 9, 2026 | Blender add-on | Retarget Mixamo/mocap to our rig. |
| 3 | **NVIDIA Kimodo** | https://github.com/nv-tlabs/kimodo | Code Apache-2.0; SOMA models under NVIDIA Open Model License | Free | Oct 15, 2026 | CLI `scripts/generate.py "prompt"`; GPU; text encoder can run on CPU | **Text-to-motion** trained on 700 h of "commercially-friendly" mocap, with keyframe/constraint control. Cloud GPU. |
| 4 | **NVIDIA ARDY** (SIGGRAPH) | https://github.com/nv-tlabs/ARDY | Apache-2.0 | Free | Oct 15, 2026 | GPU (tested RTX 4090) | Real-time streaming motion with waypoints/keyframes. Needs gated Llama-3 text encoder access. |
| 5 | **FlowHMR** | https://github.com/flowhmr/flowhmr | Apache-2.0 | Free | Dec 15, 2026 | CLI; 12 GB+ VRAM | **Video-to-mocap** to FBX. Depends on SMPL-H and SAM 3D Body (their own licenses). |
| 6 | Rokoko Vision 3.0 | https://www.rokoko.com/products/vision | Commercial service | Free tier: 30 s processing/month | 2026 | Web | Too limited for free use. |
| – | GVHMR | https://github.com/zju3dv/GVHMR | Registration license: **"We do not currently license other commercial uses, including ... animation production for entertainment."** | Free | Dec 14, 2026 | GPU | **Avoid** for monetized Shorts. |
| – | HY-Motion 1.0 | https://github.com/Tencent-Hunyuan/HY-Motion-1.0 | License **does not apply in the EU**, UK, South Korea | Free | Nov 13, 2026 | 24–26 GB VRAM | **Avoid** (France). |
| – | AMASS dataset | https://amass.is.tue.mpg.de/license.html | Non-commercial only | – | – | – | Avoid for commercial. |
| – | MoMask | https://github.com/EricGuo5513/momask-codes | MIT | Free | Sep 13, 2024 | GPU | Older baseline. |

IK / foot lock:
- Three.js: fullik (https://github.com/lo-th/fullik, MIT, Dec 18, 2026), IK-threejs (https://github.com/upf-gti/IK-threejs, MIT), THREE.IK (https://github.com/jsantell/THREE.IK, MIT, 2023).
- Blender: built-in IK constraints, scriptable.
- Secondary motion in Blender: Wiggle 2 RTX fork (https://extensions.blender.org/add-ons/wiggle-2/, v2.4.2 Dec 4, 2026, Blender 5.0/5.1), Jiggle Physics (https://extensions.blender.org/add-ons/jiggle-physics/). Both must be **baked** before render.

---

## 5. Look-dev and finish

| Rank | Tool | URL | License | Last update | Verdict |
|---|---|---|---|---|---|
| 1 | **Blender Cycles + AgX + compositor** | https://developer.blender.org/docs/release_notes/5.3/compositor/ | GPL | Blender 5.3, Nov 10, 2026 | **Main renderer for the final look.** 5.3 adds a compositor effects stack and built-in Bloom. CPU rendering works on GitHub Actions. Note Rule 11: AgX desaturates pale albedos. |
| 2 | **EEVEE (5.3)** | https://developer.blender.org/docs/release_notes/5.3/eevee/ | GPL | Nov 10, 2026 | Fast previews; new Material Lighting nodes for stylized/toon shading. Final frames: Cycles for GI/DOF realism. |
| 3 | **pmndrs postprocessing** | https://github.com/pmndrs/postprocessing | Zlib | Dec 29, 2026 | Three.js path: DOF (bokeh), bloom, vignette, noise/grain, tone mapping in merged passes. |
| 4 | **N8AO** | https://github.com/N8python/n8ao | CC0 | Dec 17, 2026 | Better SSAO for Three.js. |
| 5 | **Three.js AgX / ACES tone mapping** | https://github.com/mrdoob/three.js (0.188.0 on npm) | MIT | Dec 29, 2026 | `AgXToneMapping`, `ACESFilmicToneMapping` built in. |
| 6 | **Three.js LUTPass** | https://threejs.org/docs/pages/LUTPass.html | MIT | – | Apply .cube LUTs for the film grade. |
| 7 | **OpenColorIO** | https://github.com/AcademySoftwareFoundation/OpenColorIO | BSD-3 | Dec 22, 2026 | Color management backbone in Blender; use for consistent grade across shots. |
| 8 | **Intel Open Image Denoise** | https://www.openimagedenoise.org/ | Apache-2.0 | – | Built into Cycles; lets CPU renders use low sample counts. |
| 9 | three-gpu-pathtracer | https://github.com/gkjohnson/three-gpu-pathtracer | MIT | Dec 29, 2026 | Needs WebGPU; not practical on CPU headless. Skip. |

---

## 6. Agent-driven 3D

| Rank | Tool | URL | License | Last update | Verdict |
|---|---|---|---|---|---|
| 1 | **Headless Blender Python (`blender -b -P`)** | current clone workflow | GPL | – | Already works, including on GitHub Actions. Keep as the backbone. |
| 2 | **Official Blender Lab MCP server** | https://projects.blender.org/lab/blender_mcp | GPL-3.0 | repo updated Sep 29, 2026 | Has a background mode: `blender --background file.blend --command blender_mcp`. Useful for interactive inspection; scripts remain more reliable for batch renders. |
| 3 | **MCP for Blender** (formerly blender-mcp) | https://github.com/ahujasid/mcp-for-blender | GPL-3.0 | Dec 29, 2026 | 42k stars; designed around a running Blender GUI. |
| 4 | **Rustle3D MCP** | https://github.com/jbm-home/rustle3d | GPL-3.0 | Dec 28, 2026 | Agent-driven garment drafting and draping. |
| 5 | three.js skills / MCP | https://github.com/CloudAI-X/threejs-skills (MIT, Dec 23, 2026); https://github.com/paprika3d/paprika3d (Apache-2.0, Dec 27, 2026) | – | – | paprika3d sends daily usage summaries by default from 0.6.0; turn off if used. |
| 6 | Outside-niche creator workflow | https://www.reddit.com/r/ClaudeAI/comments/1xlk43r/i_had_claude_code_build_13_3d_youtube_shorts_in/ | – | about 2 months ago | Claude Code builds headless Blender Shorts; keys: contact-sheet frame review, a lessons file (same idea as RULES.md), one shot at a time. |
| 7 | Research | 3DCodeBench https://arxiv.org/abs/2606.01057 (May 31, 2026); SceneWright https://arxiv.org/abs/2611.40692 (Nov 30, 2026) | – | 2026 | Findings: agent failures mostly come from API mismatches and floating/disconnected parts, which matches our Rules 5 and 6. Multi-turn visual refinement helps. |
| – | toyworld-reels | https://github.com/sanskarprajapati/toyworld-reels | MIT | Nov 1, 2026 | Three.js reels kit with painted face atlases, AO, DOF, bloom, grade. Toy style, but the face-atlas idea is relevant. |

---

## Watch list (promising but immature or blocked)
- **Rustle3D**: very active but tiny community; verify GLB export quality and Linux headless GPU (Vulkan) on our box or CI.
- **Open Cloth Sim**: not on npm yet; 49 stars.
- **Blender 5.3 Cloth Dynamics**: experimental, no self-collision.
- **Blender native Gaussian splats**: "initial support", import only.
- **Blender NPR / multi-stage compositing**: design evolving.
- **Comfy Tatami**: no metalness prediction yet.
- **DressWild** and "Inverse Garment Design with Visual Agents" (https://arxiv.org/abs/2610.15582): papers, code not checked.
- **Yuru** cloth for Three.js: early milestone.
- **Kimodo / ARDY**: strong, but need a GPU and (ARDY) gated Llama access.

## License traps for Shahid (France, EU, monetized channel)
- Hunyuan3D 2.1 and HY-Motion 1.0 licenses exclude the EU.
- GVHMR excludes entertainment animation production.
- AMASS is non-commercial only.
- Ubisoft CHORD is research-only.
- Megascans (Fab Standard): commercial OK, but no standalone redistribution of the assets.

## Unresolved
- Simply Cloth Studio price was not captured.
- Whether Cloth Lab and Rustle3D run fully headless on this box was not tested (research only, nothing installed).
- Megascans download requires Shahid's Epic/Fab login.
