---
name: realistic-3d-shorts-engine
description: Build and render code-driven, ultra-HD 3D animated YouTube Shorts ("Rick's Clips" / cinematic 3D style) with real gravity, rigid-body physics, cloth/hair simulation, human-like motion, practical cinematic lighting, and frame-synced audio — runnable by an AI coding agent on a Linux box with zero CUDA required (Three.js/WebGL primary path + optional Blender bpy polish pass). Use when producing faceless animated story Shorts from an idea, script, or reference Short.
---

# Realistic 3D Shorts Engine (Code-Driven Pipeline)

This skill produces 45–75 second vertical (9:16) animated Shorts **without AI video generators**. An AI coding agent writes deterministic 3D scene, rig, physics, camera, and shader code timed to a voice-first master clock, validates it with automated geometry/motion/VLM critics, and renders crisp 1080×1920 or 1440×2560 frames at 30–60 fps.

Load only the module needed for the current stage (~10–15 KB context per step) instead of dumping the whole film into one prompt. See `references/prompts.md` for fill-in-the-blank prompt templates and 4 worked examples.

## 0. Owner Rules (read first)

- **Only a 1:1 match counts (10/10).** Before rendering any video, match 3-4 key still frames from the reference side by side (`REFERENCE | OURS`) with a strict 8-axis critic: character model and face, layers and costume, cloth, materials, lighting and grade, camera and lens, composition, environment. Iterate per frame and render motion only after the stills match.
- **Every mistake becomes a rule.** Append "Mistake / Why / Rule for next time" to the project's rules file right away. Read `references/clone-rules.md` before building; it holds the rules learned so far.
- **Premium 3D characters only.** Never base characters on flat 2D vector puppets (like CB's free Lite kit). Use one blank, faceless, rigged 3D base body and add layers: a 2D face sprite or viseme decal on the head, clothes, hair or headgear, and accessories. Crowds are copies of the base with layer and phase variations. `scripts/npc_builder.py` is a working Blender starting point.
- **Pure procedural primitives plateau at about 4.5/10.** The first clone attempt stalled there on every frame. To reach 10/10 you need: (1) an authored 3D asset library (GLB models of vehicles, foliage, props, from CC0 sources like Poly Haven, Quaternius and Sketchfab CC0, or built part by part); (2) crisp 2D alpha face sprites on the 3D head instead of modelled facial features; (3) painterly PBR weathering, roughness and bump maps, and UV decals or stencils; (4) baked volumetric fire and smoke (OpenVDB caches); (5) motion blur plus light-reactive outlines.
- **Cloth truth.** The reference channels do NOT run a cloth or physics simulator. Clothes "with gravity" are redrawn each frame against world-down and the floor, then trail the body through a damped-spring lag that settles in 8-12 frames and is dead still in holds. Use that lag as the default. Real Blender Cloth or Rapier is an upgrade for hero close-ups and wind-wrapped scarves, where it can beat the reference.
- **Delivery.** PulpSnip delivers 1440x2560 AV1 at 60fps. Target 1440x2560/60 for the top tier and 1080x1920 otherwise.
- **Look-dev before building.** First write a forensic spec of the reference frames (pixel-sampled shadow, mid and highlight colors, saturation, vignette, DOF by depth, grain, outline px, light direction, camera). See `references/lookdev-spec.md` for the worked example. The Ricks/PulpSnip look is a near-photoreal world (scanned PBR, overcast GI, aerial haze, shallow DOF) plus hybrid characters (simple blank 3D body, flat 2D face sprite, 6-7 px dark ink outlines ONLY on characters, realistic PBR costume pieces). Never outline the world.
- **Tool stack (see `references/tools.md`).** Use Poly Haven API (CC0) and Megascans via Fab (free, needs an Epic login) for world assets; Blender 5.x (Geometry Nodes cloth and hair, Line Art limited to the character collection, compositor bloom); AgX plus LUTs for the grade; clothes made with GarmentCode patterns, draped in Rustle3D (CLI/MCP, Vulkan, no CUDA) or Cloth Lab, with only loose parts (scarf, coat tails) simulated and helmets, goggles and other gear as rigid PBR meshes; Mixamo motion; TRELLIS.2 or Pixal3D on a cloud GPU for hero props.
- **License traps (owner is in the EU).** Do not use Hunyuan3D 2.1 or HY-Motion 1.0 (their licenses exclude the EU), GVHMR (excludes entertainment animation), AMASS (non-commercial) or Ubisoft CHORD (research only).
- **Progress so far.** Procedural-only reached 4.5/10. After look-dev it reached 5.5-5.8/10, with the palette matched (delta-E 2.15). The remaining gap is authored assets (photoreal aircraft, scanned foliage and ground), real cloth on loose pieces, interior character ink lines and motion blur. See `references/frame-match-log.md`.
- **Rendering.** The owner's laptop is weak (no CUDA). Preview headless on the box, and do full renders on GitHub Actions (`assets/github-render-workflow.yml`, headless Blender) or the Three.js and headless Chrome route.

---

## 1. The Look Spec (Quantitative Targets)

Every film must hit these measured targets (reverse-engineered from top-performing 30M+ view Shorts):

- **Resolution & FPS:** `1080×1920 @ 30fps` (standard cinematic) or `1440×2560 @ 60fps` (ultra-HD crisp WebGL).
- **Camera Duty Cycle:** **44% resting**, **29% slow drift**, **27% active travel**. Never float continuously like a drone.
- **Cut Discipline:** **< 1 hard cut per 20s** (average continuous shot ~15–18s; **max 3 hidden transitions/joins** per 60s Short using whip-pans, foreground wipes, or match-on-action).
- **Camera Speed & Easing:** Max angular velocity **< 120°/sec**. Travel fast between beats, **ease-out smoothly to a full stop** before the key story word lands.
- **Lens & Parallax:** Wide-to-normal FOV (**35–48° vertical FOV** / 24–35mm equiv.) placed close to subjects with explicit **foreground, midground, and background layers** so every move produces strong 3D parallax.
- **Lighting (Warm/Cool Contrast):** Never flat uniform light. Use **visible practical light sources** (warm 2700–3200K lanterns/lamps/fire) contrasting against **cool 6500–9000K shadows/moonlight/snow**, low sun angles with long crisp shadows, subtle bloom on practical emitters, atmospheric horizon haze, and shallow depth of field. Shift lighting palette on the story twist.
- **Materials & Outlines:** Real-life part-by-part geometry (vehicles, tools, architecture built with real bevels, bolts, panels) + PBR materials (roughness/metalness/normal maps) + **light-reactive ink outlines** (thinner on the lit side, thicker in shadow).
- **Acting & Pacing:** Narration at **3.5–4.0 words/sec**; immediate strange-act hook in line 1 (0–3s, no intro). Characters show **one clear emotion per line**, turn heads independently of bodies, and **freeze cleanly once a pose lands** (no idle bobbing/blinking while speaking); save exaggerated meme/close-up faces for the comedic/dramatic peak.

---

## 2. The 8-Stage Modular Pipeline

Run strictly in order. Stop for human approval at **Stage 1 (Story/Script)**, **Stage 3 (Storyboard/Blocking Proof)**, and **Stage 8 (Final QC)**.

### Stage 1 — Story, Fact-Check & Script
1. Pitch 3 true/weird/high-stakes stories around the topic (each explainable in 1 sentence).
2. Write a **135–165 word script** (~45–60s at 3.5–4.0 wps):
   - **0–3s Hook:** Drop directly into the strangest action or contradiction. No "In 1926..." warm-up.
   - **3–40s Escalation:** 3–4 escalating beats where doubters laugh or stakes climb.
   - **40–55s Twist & Payoff:** Reveal the hidden mechanism/irony visually on screen.
3. Verify any historical/technical facts before locking the script.

### Stage 2 — Voice-First Master Clock (Audio Drives Everything)
1. Generate narration **before writing any animation code** using **Fish Audio** (preferred, supports per-line emotion tags like `[excited]`, `[deadpan]`, `[whispering]`), **ElevenLabs**, or a recorded human voice.
2. Extract **word-level timestamps** (JSON array of `{ word, start_s, end_s, frame_start, frame_end }` via WhisperX / Faster-Whisper / TTS alignment API).
3. This `word_clock.json` is the single source of truth: every camera landing, character gesture, cloth impulse, explosion, SFX hit, and caption chunk binds to exact frame numbers from `word_clock.json`.

### Stage 3 — Shot Direction & Plan (`shot_plan.json`)
1. For every sentence, answer: *"Where should the viewer be looking when this line ends?"*
2. Output `shot_plan.json` defining:
   - `sets[]` (max 2–3 rich connected 3D sets so the camera can glide between them without hard cuts)
   - `cast[]` (character IDs, proportions, outfit cloth pieces, hair/mustache secondary props, initial marks)
   - `beats[]` (start/end frame from `word_clock.json`, camera spline keyframes, FOV, focus target, resting/drifting/moving tag, character action + expression, physics event, SFX cue)
3. **Rule:** Every physical object named in the narration must appear on screen on the exact word it is spoken.

### Stage 4 — Cast, Props & World Assembly
1. Build sets from real-life references **part by part** (ground, walls, ceiling, practical lamps, furniture, foreground framing props, distant sky/backdrop).
2. Build characters as **hierarchical articulated rigs** (root -> pelvis -> spine -> chest -> independent neck/head -> shoulders/elbows/wrists -> hips/knees/ankles) with swappable facial expression decals/rigged brows+mouth and separate outfit meshes (coat, scarf, cape, hat, hair locks, mustache) ready for physics.
3. Keep reusable assets in `assets/` (characters, props, light rigs, SFX) so later Shorts reuse instead of rebuilding.

### Stage 5 — Physics, Cloth, Soft-Body & Human Motion (Core Realism Layer)
Apply concrete physics settings depending on render path:

#### A. Cloth (default: redraw + damped-spring lag as in Section 0; real simulation below is the hero-shot upgrade)
- **Blender (`bpy`) Cloth Modifier:**
  - Subdivide garment mesh cleanly (quads, 1–3 cm edge length) and assign a `PIN` vertex group at shoulders/collar/waist.
  - `quality_steps = 8` (12 for fast motion), `mass = 0.3` kg (cotton/wool) or `0.15` kg (silk scarf), `air_damping = 1.5`, `tension_stiffness = 15`, `bending_stiffness = 0.5` (scarf) to `5.0` (heavy coat).
  - Enable **Object Collisions** on character torso/limbs/props (`distance_min = 0.008m`, `friction = 5.0`) + **Self Collisions** (`distance_min = 0.005m`).
  - Add a subtle `WIND` force field (`strength = 1.5–4.0`, `noise = 1.0`) for outdoor scenes and bake cache before rendering.
- **Three.js / WebGL (Zero-CUDA Path):**
  - Use a **Verlet integration cloth grid** (12×18 vertices for coats/capes, 4×14 for scarves) pinned to character shoulder/neck bone world transforms each substep (`dt = 1/120s`, 4 constraint solver iterations, gravity `-9.81 m/s²`, aerodynamic drag + wind noise, sphere/capsule colliders on torso and thighs).

#### B. Hair, Mustaches & Soft-Body Secondary Motion
- **Blender (`bpy`):** Soft Body or Spring-Bone constraints on hair locks, mustaches, hat brims, and pouches (`mass = 0.1`, `goal_spring = 0.65`, `goal_damping = 8.0`, `goal_min = 0.4`) so hair/mustaches trail 2–4 frames behind head turns and settle with natural overshoot.
- **Three.js / WebGL:** Critically-damped **2nd-order spring-damper** (`stiffness = 120–180`, `damping = 14–20`) on hair/mustache/strap bone rotations driven by head linear & angular acceleration.

#### C. Rigid-Body, Gravity, Material Impact & Destruction
- **Blender (`bpy`):** Rigid Body World (`gravity = (0, 0, -9.81)`, `substeps_per_frame = 10`, `solver_iterations = 20`). Match restitution & friction to material: steel (`friction=0.4, bounciness=0.15`), wood (`friction=0.6, bounciness=0.2`), glass/stone debris (pre-fractured with **Cell Fracture**, switched from kinematic to active dynamic on exact impact frame).
- **Three.js / WebGL:** **Rapier3D (`@dimforge/rapier3d-compat`)** WASM deterministic physics stepped at fixed `1/60s` or `1/120s` per rendered frame (never wall-clock `requestAnimationFrame`!). Use vehicle raycast/spring-damper suspensions for tanks/cars/trains so chassis pitches on braking and compresses on landing.

#### D. Realistic Human Motion & Contact
- **Motion Source:** Retarget **Mixamo / CMU BVH** mocap clips onto the character armature (Blender `bpy` Rokoko/Auto-Rig retargeting or Three.js `AnimationMixer` + `SkeletonUtils.retargetClip`), blended with procedural IK/FK for hero beats.
- **Anti-Foot-Slide Rule:** Lock stance foot world `(x, y, z)` via **2-bone Foot IK** during ground contact phase; character root velocity must equal foot stride distance divided by contact duration.
- **Anti-Clip & Contact Rule:** Snap hands to prop grip sockets via **Hand IK** + `Child Of` constraint (Blender) or parent socket attachment (Three.js) on exact grab frames.
- **Anticipation & Foreshortening:** Every heavy hit/jump/throw has a **4–8 frame wind-up (anticipation)** in the opposite direction before peak velocity, followed by **impact hold (2–3 frames)** + camera micro-shake + recoil. For extreme punches/charges, widen lens briefly or drive the foreground limb straight toward the camera near-plane for exaggerated foreshortening.

### Stage 6 — Camera Splines, Lighting & Fast Proof
- Animate camera along smooth **Catmull-Rom / Bezier splines** with cubic ease-in/ease-out. Enforce `< 120°/sec` turn rate and `44% rest / 29% drift / 27% move`.
- Render a **5-second opening proof** + low-res **full moving animatic** (480p @ 15fps in headless Chrome, takes ~15 seconds) before committing to final render.
- Review timing against `word_clock.json`. Fix pacing/staging here while changes cost seconds.

### Stage 7 — Final Render Pass (Choose Path)

| Path | Best For | Hardware Needed | Speed (60s Short) | Cost |
|---|---|---|---|---|
| **Path A: Three.js / WebGL + Headless Chrome + FFmpeg** *(Primary Default)* | Crisp 1080p/1440p @ **60 fps**, fast iteration, PulpSnip-style ultra-HD realism, zero CUDA | Any Linux box (`node`, `google-chrome`, `xvfb-run`, `ffmpeg`) | **2–6 min** | **$0** |
| **Path B: Blender `bpy` EEVEE Next** | Upgraded volumetric shafts, native Blender Cloth/Soft-Body, Freestyle/LineArt outlines | Linux CPU/GPU or AMD/NVIDIA laptop | **5–15 min** | **$0** |
| **Path C: Blender `bpy` Cycles (Cloud GPU)** | Maximum cinematic bounce light, path-traced glass/metal/fire, GURWO/CB 3D Cinematic look | On-demand cloud RTX 4090 (RunPod / Vast.ai / Modal) | **10–15 min** | **~$0.10–$0.15/video** |

**Deterministic Frame-Stepping (Path A — Three.js):**
- Expose `window.renderFrame(frameIdx)` in the scene HTML so physics, cloth, particles, and camera advance deterministically by `dt = 1 / FPS`.
- Drive headless Chrome via Puppeteer/Playwright (`--use-gl=angle --use-angle=swiftshader-webgl` or GPU if present), capture PNG/WebP frames, and pipe directly into FFmpeg:
  `ffmpeg -framerate 60 -i frame_%05d.png -i master_mix.wav -c:v libx264 -crf 16 -pix_fmt yuv420p -c:a aac -b:a 192k final_short.mp4`

### Stage 8 — Sound Mix, Captions & Automated + Blind-Critic QA Gate
1. **Audio Mix (FFmpeg / Python):**
   - Voiceover normalized to **-14 LUFS** (peaks -1 dBTP).
   - Frame-synced SFX (footsteps, cloth rustle, metal clanks, whooshes, impacts) at **-18 to -12 dB** relative to voice.
   - Subtle room tone + ducked music bed at **-24 to -20 dB** under voice (swelling only on beat pauses).
2. **Captions:** Bold sans-serif, high-contrast white/yellow with thick black outline (`3–4px`), 1–3 word dynamic chunks synced to `word_clock.json`, positioned in the lower-middle safe zone (**never covering a character's face** and clear of YouTube Shorts right-side UI buttons).
3. **Run the QA Gate (mandatory before delivery):**
   - **Deterministic script checks:** (a) camera angular velocity `< 120°/s` on every frame; (b) zero AABB body-through-furniture penetrations; (c) zero character feet > 2 cm above ground during stance (no floating); (d) zero foot-position drift during stance frames (no sliding); (e) zero clipped heads at frame edge; (f) zero frozen/duplicate frames; (g) A/V duration match within 1 frame.
   - **Multimodal VLM Critic:** Send the rendered MP4 to Gemini (or VLM) with the **Critic Prompt** in `prompts.md` to check realism, physics weight, audio sync, and visual clarity.
   - **Blind A/B Check:** Shuffle 4 frames from your render with 4 frames from a top reference Short and ask a fresh VLM which look weaker and why.
   - **Rule Capture:** Every visual bug you fix gets added to your project's `rules.md` so the engine never repeats it.

---

## 3. Tool & Cost Summary

- **AI Coding Agent:** Claude Code / Codex / Grok Bot running this skill.
- **TTS + Word Timestamps:** Fish Audio (~$0.07–$0.14/Short) or ElevenLabs, or free human voice + local Whisper alignment.
- **SFX Library:** CC0 sound packs (Freesound / Sonniss GDC / Kenney) indexed by tag in `assets/sfx/`.
- **Renderer:** Free local Three.js + Headless Chrome + FFmpeg (Linux box, no CUDA) or optional Blender EEVEE Next ($0) / Cloud Cycles (~$0.12/Short).
- **VLM QA Critic:** Gemini API (`gemini-3.5-flash-lite` / `gemini-3.8-flash`, pennies per video).
