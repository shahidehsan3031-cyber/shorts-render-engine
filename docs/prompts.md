# Prompt & Code Templates — Realistic 3D Shorts Engine

Companion helper file for `SKILL.md`. Fill in `{{SLOTS}}` and load only the template for your current pipeline stage.

---

## Template 1 — Story Pitch & Script (Stage 1)

```text
You are writing a 50–60 second faceless 3D animated YouTube Short in the style of high-retention true/weird historical & engineering stories.

Topic / Seed: {{TOPIC_OR_SEED}}
Target length: {{TARGET_WORDS | default: 150}} words (~{{TARGET_SECONDS | default: 50}}s at 3.5–4.0 words/sec).

Rules:
- Line 1 (0–3s) MUST be the strangest physical action or contradiction. No date/location intro.
- Structure: Hook (1 sentence) -> Setup & Doubters Laughing (2–3 sentences) -> Escalation (3–4 sentences) -> Mechanical/Tactical Twist (2–3 sentences) -> Punchy Payoff (1–2 sentences).
- Write for VISUALS: every sentence must contain a concrete physical object, action, or spatial contrast that a 3D camera can show.
- Add Fish Audio / TTS emotion tags in brackets before each line: [excited], [deadpan], [building], [whispering], [laughing], [intense].

Output:
1. 3 pitch options (1 sentence each + why it's visually cinematic).
2. After I pick one, output the full script with emotion tags and a fact-check note.
```

---

## Template 2 — Director's Shot Plan JSON (Stage 3)

```text
Act as a 3D Film Director. Convert the locked script and word_clock.json into shot_plan.json.

Inputs:
- Script: {{SCRIPT}}
- Word timestamps: {{WORD_CLOCK_JSON}}
- Visual Style Preset: {{STYLE | choices: "3d-cinematic", "ultra-hd-webgl-60fps", "stylized-ink-3d", "zelva-two-tone"}}

Strict Director Rules:
1. Answer for every sentence: "Where should the viewer be looking when this line ends?"
2. Camera duty cycle MUST target ~44% resting, ~29% slow drifting, ~27% active travel.
3. Max 3 hidden scene joins across the entire Short (use whip-pans, foreground wipes, or match-cuts — avoid random hard cuts).
4. Max camera angular speed < 120 deg/sec. Camera MUST ease-out to a full stop on every key reveal word.
5. Every physical object named in narration MUST be visible in frame on the exact word frame.
6. Lighting MUST have warm/cool contrast from visible practical sources (no flat uniform light) and shift mood at the twist.
7. Specify exact physics cues per beat: cloth pieces (scarf/coat/cape), hair/mustache secondary lag, rigid-body impacts, anticipation frames (4–8f wind-up), and any exaggerated foreshortening shots.

Output strict JSON with keys: sets[], cast[], lighting_rigs[], beats[] (each beat: id, start_frame, end_frame, camera_mode, cam_from, cam_to, look_at, fov, character_actions[], physics_events[], sfx_cues[]).
```

---

## Template 3 — Three.js / WebGL Scene & Physics Builder (Stages 4–6, Zero-CUDA Path)

```text
Build a self-contained deterministic Three.js + Rapier3D + Verlet Cloth scene in scene/index.html that implements shot_plan.json.

Technical Requirements:
- Canvas resolution: {{WIDTH | 1080}}×{{HEIGHT | 1920}}, FPS: {{FPS | 60}}.
- Deterministic frame stepping: expose window.renderFrame(frameIndex) that steps Rapier3D + Verlet cloth + spring-bones + particle emitters + camera splines by fixed dt = 1/FPS and renders one frame. NO wall-clock Date.now() or requestAnimationFrame dependence during export.
- Geometry: build every hero prop and set part-by-part from real-life proportions (bevels, bolts, panels, interiors, foreground framing props).
- Materials & Lighting: MeshStandardMaterial / MeshPhysicalMaterial with procedural canvas normal/roughness maps, PCFSoftShadowMap (2048×2048), visible practical PointLights/SpotLights with UnrealBloomPass, warm/cool Hemisphere + Directional key light, subtle FogExp2, and BokehPass DOF.
- Light-Reactive Ink Outlines (if stylized): custom ShaderMaterial inverted-hull outline whose extrusion thickness scales by mix(0.4, 1.6, 1.0 - max(dot(normal, lightDir), 0.0)) (thinner on lit side, thicker in shadow).
- Cloth & Hair Physics: Verlet cloth grid pinned to shoulder/neck bones with torso capsule collision + wind force; 2nd-order spring-damper on hair locks & mustaches.
- Human Motion & Contact: 2-bone Foot IK locking stance feet to ground y=0 (zero sliding, zero floating); Hand IK snapping hands to prop grip sockets (zero clipping); independent head yaw/pitch; freeze pose cleanly on landing (no idle bounce while speaking).
- Emit qa_telemetry.json logging per-frame camera angular velocity (deg/s), min/max foot-ground delta, hand-prop distance, and head screen-space bounding box.
```

---

## Template 4 — Blender Python (`bpy`) Cinematic Polish & Physics Script (Stage 5–7 Optional Pass)

```text
Write a headless Blender 4.x/5.x Python script (build_blender.py) that imports or rebuilds shot_plan.json with cinema-grade physics and lighting.

Must configure via bpy:
1. Render Engine: {{ENGINE | "BLENDER_EEVEE_NEXT" or "CYCLES"}} at {{WIDTH | 1080}}×{{HEIGHT | 1920}}, {{FPS | 30}} fps, AgX Color Management, Medium-High Contrast look, Motion Blur enabled (shutter 0.5), Camera DOF enabled (f-stop 2.8 focusing on active speaker/prop).
2. Cloth Simulation on coats/scarves/capes: ClothModifier (quality=8, mass=0.3, air_damping=1.5, tension=15, bending=1.0, pin_group="PIN", use_collision=True, use_self_collision=True, distance_min=0.006) + CollisionModifier on character body/props + subtle Wind force field. Bake point cache before render.
3. Soft-Body Secondary Motion on hair/mustaches: SoftBodyModifier (mass=0.1, goal_spring=0.65, goal_friction=8.0, goal_min=0.4).
4. Rigid-Body World: gravity=(0,0,-9.81), substeps_per_frame=10, solver_iterations=20. Material-accurate friction/restitution and Cell Fracture dynamic activation on impact frames.
5. Lighting: Practical emissive lamps + Area/Spot lights (warm 2900K inside vs cool 7500K moon/sky outside) + Principled Volume world scatter (density 0.015) for light shafts + Compositor Glare (FOG_GLOW) node.
6. Outlines (optional stylized look): Grease Pencil Line Art modifier or inverted-hull shader with light-facing thickness falloff.
```

---

## Template 5 — Multimodal VLM Critic & Fix-Loop Prompt (Stage 8)

```text
You are a ruthless 3D Animation QC Director reviewing a rendered Short before publishing.
Watch and listen to the attached video frame-by-frame and report ONLY concrete defects with exact timestamps:
1. Physics & Contact: Any floating feet, foot sliding, hands clipping through props, stiff/plastic cloth or hair, weightless impacts, missing anticipation?
2. Camera & Composition: Any whip-pan smearing (>120 deg/s), aimless drone floating, clipped heads at frame edge, captions covering faces?
3. Lighting & Readability: Any flat/muddy frames where subject blends into background? Is warm/cool contrast clear?
4. Audio & Timing: Does every action and caption land on the exact spoken word? Is music too loud over voice?
5. Blind Realism Score (1–10): Compare against top viral 3D Shorts (Rick's Clips / PulpSnip / GURWO). List the top 3 fixes that will raise the score the most, phrased as exact code/parameter changes AND as permanent rules to append to rules.md.
```

---

## Worked Examples (4 Reference-Matched Specs)

### Example 1 — Warm/Cool Train Interior Mystery (GURWO CLIPS Style)
- **Scene:** 1926 snowbound mountain railway carriage interior -> exterior snow siding (1 continuous glide out the train door, 0 hard cuts).
- **Lighting:** Warm 2800K hanging brass oil lanterns inside carriage (soft bloom, specular gleam on wooden curved ceiling and wax-sealed silk bales) contrasting with deep 8000K icy blue blizzard exterior.
- **Physics:** Lanterns pendulum-swing on train brake deceleration; armed guards' wool coats and red/yellow scarves sway with Verlet/Cloth lag; snow particles blow diagonally at 6 m/s when door opens; teacup rocks on table with rigid-body limit.
- **Camera:** Starts macro on brass lantern (35mm FOV), slowly dollies back to reveal two guards gripping shotguns over silk crates (rests 3.5s on key line *"on purpose"*), glides past foreground crate (parallax wipe) out into snow down to the brakeman's lantern.
- **Audio/Captions:** Deadpan storytelling voice (3.5 wps), metallic brake screech + wind howl on door open, white bold sans-serif captions with thick black stroke in lower-center.

### Example 2 — High-Speed Vehicle Gravity Jump (PulpSnip 60fps Ultra-HD WebGL Style)
- **Scene:** 1930s Soviet BT-7 tank ripping off its steel tracks on a dirt riverbank and launching off a wooden ramp over a river at 60fps (1440×2560).
- **Lighting:** Crisp late-afternoon directional sunlight (low 25° elevation) casting razor-sharp long shadows across dirt and water, bright blue sky dome with volumetric cloud cards, sun-glint specular reflections on river ripples.
- **Physics:** Rapier3D 8-wheel independent coil-spring suspension visibly compressing on ramp entry and bottoming out on landing; 14-ton parabolic ballistic arc under `g = -9.81 m/s²`; spinning rubber road wheels kicking up gravel & dust particle emitters; driver's leather helmet straps and scarf whipping backward in 70 km/h slipstream; water splash particle burst + camera micro-shake on touchdown.
- **Camera:** Low-angle wheel-level tracking shot -> whip-pan to bridge guard laughing -> FPV driver seat view over ramp -> wide slow-motion apex hold (camera rests while tank sails over boats) -> fast ease-out landing shot.
- **Audio/Captions:** High-energy narration (3.8 wps), roaring diesel engine + steel track clatter + heavy suspension thud, ALL-CAPS white bold sans-serif captions with thick black outline.

### Example 3 — Fire & Moonlight 3D Cinematic Army (AI with CB Style)
- **Scene:** Ancient desert battlefield at night — 1,001 hollow iron horse-riders lit from within by glowing embers facing charging war elephants.
- **Lighting:** Cool indigo moonlight rim-lighting silhouettes against warm 2400K fiery orange interior glow pouring through iron helmet visors and seams; heavy volumetric ember/smoke haze; shallow DOF (f/2.0) blurring foreground spear tip into creamy bokeh.
- **Physics:** Instanced 1,001 riders with staggered procedural idle/charge offsets; billowing cloth banners and leather cloaks under desert wind; fiery spark emitters rising with buoyancy + turbulence; blacksmith's mustache and hair locks lagging 3 frames behind as he leaps off the igniting iron horse; heavy ground-shake dust rings under elephant footsteps.
- **Camera:** Starts inside hollow iron helmet looking out through eye-slit -> FPV dive riding a flaming arrow over the 1,001-rider formation -> macro close-up on boiling oil dripping down iron cheek -> orbital hero sweep.
- **Audio/Captions:** Deep theatrical narration (3.0 wps), layered ship-horn + roar for elephant, metallic clinks, fire crackle, orchestral percussion ducked -22 dB under voice.

### Example 4 — Weapon Impact & Exaggerated Foreshortening Duel (PulpSnip / Rick's Clips Action Style)
- **Scene:** Medieval dirt arena — a knight flips his longsword upside down (Mordhau grip), grabs the bare steel blade in leather gauntlets, and swings the crossguard like a warhammer against an armored giant.
- **Lighting:** Golden-hour sunset backlight kicking up bright rim-lit dust clouds, deep warm shadows across the dirt pit, metallic specular glint flashing along the steel blade.
- **Physics:** 6-frame anticipation wind-up (shoulders twist back, rear foot plants firmly via Foot IK with zero slide, surcoat cloth trails behind torso rotation); **exaggerated foreshortening** as the iron pommel swings straight toward the 28mm camera lens; 3-frame impact hit-stop on helmet contact with rigid-body sparks, dented steel sound, and shockwave dust ring; giant staggers back with realistic center-of-mass transfer and helmet plume whipping forward.
- **Camera:** Low heroic angle under giant -> quick whip-pan to knight's leather hands gripping blade (Hand IK locked tightly to steel edge, zero clipping) -> dynamic arc tracking the swing into macro impact freeze.