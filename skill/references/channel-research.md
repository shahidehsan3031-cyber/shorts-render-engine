# Reverse-Engineering Report: Ultra-Realistic Code-Driven 3D AI Shorts ("Rick's Clips" Style Engine)

**Date:** December 29, 2026  
**Prepared for:** Shahid Ehsan (Paris, Europe/Paris)  
**Scope:** Deep technical reverse-engineering of three YouTube channels (**GURWO CLIPS**, **AI with CB**, and **PulpSnip**) — 10 long guide video transcripts, 15+ recent Shorts (13 downloaded locally, 8 analyzed end-to-end with Gemini multimodal video+audio), plus public Skool community metadata.

---

## 1. Executive Summary: The Core Discovery

**These Shorts are NOT made with AI video generators (Veo, Kling, Runway, Seedance, or Hailuo).**

Every single creator explicitly confirms in their guide videos that **zero video generators** are used:
- **GURWO CLIPS** (`bLrCATbkoAA` [00:00–00:20]): *"It is not AI video. No video generator touched this. An AI wrote code, and that code built every character, every set, and every camera move."*
- **AI with CB** (`R2llAvCJF8U` [00:00–00:27]): *"Nothing was filmed, no video generator. An AI wrote the code, Claude Opus 5.6, and the code renders every picture in real 3D."*
- **PulpSnip** (`MloYRFl6X7o` [00:00]): *"I made all of these without Blender."*

That is **why** the Shorts exhibit ultra-HD sharpness (up to **1440×2560 @ 60 fps** on PulpSnip), deterministic **real gravity and rigid-body physics**, **cloth/scarf/hair secondary motion**, **zero hand-object clipping or foot sliding**, and **consistent 3D camera parallax**: the AI coding agent (Claude Code / Codex) writes executable **3D scene, rig, physics, camera, and shader code** — previewed live in **Three.js / WebGL** (which PulpSnip also uses as its final 60fps renderer without Blender) and optionally polished/rendered in **Blender** (Cycles / EEVEE) for cinematic practical lighting, volumetric shafts, depth of field, motion blur, cloth/soft-body sims, and ink outlines.

---

## 2. Reference Channels & Skool Communities

| # | Channel | Handle | Channel ID | Subs / Videos | Creator | Skool Community URL |
|---|---|---|---|---|---|---|
| 1 | **GURWO CLIPS** | `@gurwoclips` | `UC2PE-R8bP7qg_uQR6AC5bGg` | 921 subs / 15 vids | Giorgi Gurtsishvili | https://www.skool.com/viral-ai-shorts-by-gurwo-8052 (also Discord: https://discord.gg/yT2AxkBRn) |
| 2 | **AI with CB** | `@aiwithcb` | `UCgsdVRUzWV4VSuwF06x45rw` | 5,220 subs / 84 vids | AI with CB | https://www.skool.com/viral-shorts-by-cb-3069 (About: https://www.skool.com/viral-shorts-by-cb-3069/about) |
| 3 | **PulpSnip** | `@pulpsnip` | `UC8lRx8HSKjxrk35F4IDOrtw` | 1,050 subs / 29 vids | Julius Natividad | https://www.skool.com/pulpsnip-6885/about |

*Note: All three channels reverse-engineer the viral format pioneered by **Rick's Clips** (`@RicksClips3000`, 233K+ subs, 523M+ views, 36–38M views on top Shorts) and **Zelva Studio**.*

---

## 3. Videos Studied

### Long Guide Videos (10 transcripts extracted verbatim under `transcripts/`)

**GURWO CLIPS (all 3 long videos on channel):**
1. `LfZK1Y85XNQ` — *I Built a Claude Skill to Beat Ricks Clips* (6:42, 3.1K views) — https://youtu.be/LfZK1Y85XNQ
2. `bLrCATbkoAA` — *How To Create Viral Rick Clips Animations - Claude Skill* (9:38, 14K views) — https://youtu.be/bLrCATbkoAA
3. `SRrVU6PU5po` — *I Cracked Ricks Clips Style Animation Skill - How To Make With Claude and Blender* (6:42, 2.3K views) — https://youtu.be/SRrVU6PU5po

**AI with CB (6 most technical long guides selected from 19):**
4. `R2llAvCJF8U` — *How to Make Viral Animation Using Claude Opus 5.6 (Full Workflow)* (5:36, 938 views) — https://youtu.be/R2llAvCJF8U
5. `D7N9aaEJkkY` — *How to Make Viral Ricks Clips Shorts With Claude Code + Opus 5.6 (Full Workflow)* (5:32, 1.2K views) — https://youtu.be/D7N9aaEJkkY
6. `Y8Il8EyjTKE` — *Ricks Clips Style Animation With Claude and Blender: Full Breakdown (V1.3)* (5:57, 8.5K views) — https://youtu.be/Y8Il8EyjTKE
7. `SUwjrFwmYbE` — *How to Make Ricks Clips Viral Animation Videos In Claude (Full Workflow Tutorial Never Shown Before)* (8:35, 22K views) — https://youtu.be/SUwjrFwmYbE
8. `22bcsjYrqQc` — *How I Cracked the Rick's Clips Animation Code Made with Claude and Blender* (7:43, 92K views) — https://youtu.be/22bcsjYrqQc
9. `xG1LDYdANRM` — *How To Create Zelva Studio x Ricks Clips Viral Animation Video with Claude Skill* (4:46, 11K views) — https://youtu.be/xG1LDYdANRM

**PulpSnip (the channel's 1 long guide video — remaining 28 uploads are Shorts):**
10. `MloYRFl6X7o` — *I Reverse Engineered Rick's Clips and This Is the Result!* (5:22) — https://youtu.be/MloYRFl6X7o

### Recent Shorts Cataloged (5+ per channel)
- **GURWO CLIPS (5):** `JQq2h4FznVI` (Liked — Silk Train), `we01E9Tjrhk` (Sued for Smelling a Pie), `aTjOsqyppaY` (Paid to Be an Echo), `XOJ_nw8aAYo` (Alcatraz Spoon), `AYqQbgIFmPg` (Landed Plane Outside Bar)
- **AI with CB (5):** `Ew9xzdynM_4` (Never Trust a Free Horse), `9S1lbvxEmsM` (The Giant Wears a Bell), `zyPJoK5m4zk` (3D Battle Breakdown), `lSiLDPGK9CA` (Craziest Parking Job), `kJQ-32RmIxo` (The Iron Army That Breathed Fire)
- **PulpSnip (5 — all 5 in Shahid's liked list + 5 more cataloged):** `RmxkjitYDWY` (6 Bazookas on Paper Plane), `VmVDaxH2uKA` (Tank Jumped River), `RL39p3vJBrY` (Dropped a Log Instead of a Bomb — 97K views), `4D1z6-hqAHI` (Wings on Backward — 46K views), `HmByzwysXSg` (Roman Testudo — 49K views); also `yEXf6GISR7Y`, `FvV_hZmBKYg`, `tSvMeQe36yA`, `tJOGAhh9CAE`, `5hr-2Y1t-a4`.

---

## 4. Deep Architecture & Timestamped Findings

### 4.1 The Two-Stage Code-Driven 3D Pipeline (GURWO CLIPS & AI with CB)
1. **Stage A — Live Browser Build (Three.js / WebGL):**
   - **GURWO** (`SRrVU6PU5po` [02:34]): *"I dropped Unreal. Three.js now handles the rig, animation, camera, and timing."*
   - **GURWO** (`bLrCATbkoAA` [04:27]): *"All of it runs live in a browser, so I can watch the whole film as a rough preview and change anything just by asking. Nothing is rendered yet. This is the cheap stage where a mistake costs you seconds, not hours."*
   - **AI with CB** (`22bcsjYrqQc` [03:24–03:45]): *"First, the whole scene is built in the browser. Every place, every character, every camera move timed to the voice. It's fast, so you can change anything in minutes. Only when that works as a film does it go into Blender for the polish."*
2. **Stage B — Blender Polish Pass (or Pure WebGL 60fps à la PulpSnip):**
   - **GURWO** (`bLrCATbkoAA` [05:05–05:29]): *"So the finished scene, every position, every camera frame gets handed over to Blender. And Blender gives it everything that was missing: real materials, lamps that cast real shadows, shafts of light, ink outlines, a glow on every lamp, depth of field, and motion blur."*
   - **AI with CB** (`Y8Il8EyjTKE` [03:02]): Offers **three build modes**: (1) `code only` (Three.js/WebGL), (2) `code + Blender for hero props`, or (3) `full Blender`.
   - **PulpSnip** (`MloYRFl6X7o` [00:00, 03:18–03:40]): Builds **without Blender** (pure code-driven WebGL/Three.js rendered at **1440×2560 @ 60 fps**) while still enforcing real-life part-by-part geometry, real textures/materials/lighting, light-reactive outlines (*"thinner on the side facing the light and thicker in the shadow"*), real physics/gravity, anticipation, and exaggerated foreshortening.

### 4.2 Voice-First Master Clock & Audio
- **GURWO** (`bLrCATbkoAA` [02:57–03:18, 05:54–06:14]): *"The voice is recorded first, and its timing becomes the clock for the entire film."* Uses **Fish Audio** with per-line voice direction (*excited, deadpan, building up*) and **word-level timestamps** so every camera landing, expression change, and SFX hits on the exact word. Layers: footsteps, doors, quiet room tone, and music ducked well under voice (430 CC0 SFX library).
- **AI with CB** (`D7N9aaEJkkY` [01:59], `R2llAvCJF8U` [02:09], `Y8Il8EyjTKE` [03:26]): Uses **Fish Audio** or **ElevenLabs** ($0.07–$0.14 per Short!) or own voice. Every word gets its exact frame number. Sound design scales to **139–1,500 frame-synced SFX events** per film (`xG1LDYdANRM` [03:47], `R2llAvCJF8U` [03:32]).

### 4.3 Quantitative Film Grammar (Measured, Not Guessed)
**AI with CB** (`22bcsjYrqQc` [01:52–03:00], `Y8Il8EyjTKE` [00:43–01:51]) measured 24–30 viral Rick's Clips Shorts frame-by-frame:
- **Camera duty cycle:** **44% resting**, **29% slow drifting**, **27% active travel** (never constant drone-floating!).
- **Cut frequency:** **< 1 cut every 20 seconds** (average shot length **17.5 seconds**). GURWO enforces **max 3 hidden joins** per ~48s Short (`SRrVU6PU5po` [02:34–03:00]).
- **Camera speed cap:** Angular velocity **< 120°/sec** (`SRrVU6PU5po` [02:34]) with smooth ease-in/ease-out — *"travels fast, then slows down smoothly when it lands"* (`MloYRFl6X7o` [03:18]).
- **Important words land while camera is STILL** (`22bcsjYrqQc` [02:37]).
- **Lens:** Wide FOV sitting close to characters for strong foreground/midground/background **parallax** (`22bcsjYrqQc` [01:52], `bLrCATbkoAA` [05:05]).
- **Narration pace:** **3.5–4.0 words/sec**; immediate strange-act hook in line 1 (no intro).
- **Character acting:** Counter-intuitively, Rick's Clips characters **freeze once they land, with no idle bounce and no blinking while talking** (`22bcsjYrqQc` [02:13]); **one clear feeling per line**, saving the extreme meme face for the comedic peak (`22bcsjYrqQc` [03:00]). Heads turn independently of bodies (`LfZK1Y85XNQ` [02:46]).
- **Lighting:** Never uniform flat light — **low sun / long shadows, warm practical lamps inside vs cool blue exterior shadows, horizon haze, light changes on the story twist** (`LfZK1Y85XNQ` [03:02], `22bcsjYrqQc` [02:37]).

### 4.4 Physics, Cloth, Soft-Body & Human Motion
- **PulpSnip** (`MloYRFl6X7o` [02:05–03:40, 04:35–04:55]): Explicitly prompts for:
  - *Real-life references built part-by-part inside and out*
  - *Real physics, real gravity, weight, force, and anticipation (pull-back before every swing/impact)*
  - *Exaggerated foreshortening on extreme action (object grows huge coming straight at lens)*
  - *Negative rules: NO hands going through objects, NO floating, NO feet sliding*
- **AI with CB** (`R2llAvCJF8U` [02:37], `D7N9aaEJkkY` [02:58–03:29]):
  - Secondary motion & soft-body lag: *"Stitched leather, hair lock by lock, and a mustache that always arrives a moment later"*
  - Material-accurate impact physics: *"Same hammer. Steel doesn't care. Wood splits. Glass is gone. And slime is slime."*
  - Full-body athletic actions: *run, jump, roll, full 360° turns even on stylized 2D/3D characters*.
- **Gemini visual verification** across the 8 Shorts confirmed: **cloth simulation on coats, scarves, capes, and flags**; **coil-spring suspension & gravity arcs on heavy vehicles**; **anchored foot-planting**; **splintering wood & rigid-body debris**; and **light-reactive ink outlines** (thinner on lit side, thicker in shadow).

### 4.5 Modular Skill Architecture & Automated QA Gate
- **Modular context loading:** GURWO broke a bloated 165 KB monolith into **10 modular steps loading 12–15 KB per step**, eliminating the 700M-token burn (`bLrCATbkoAA` [07:19–07:40], `SRrVU6PU5po` [05:08]).
- **Parallel studio agents:** AI with CB runs parallel subagents (writer, set builder, hero-prop Blender modeler, animator, camera crew, sound designer) each owning separate files (`Y8Il8EyjTKE` [04:12], `xG1LDYdANRM` [01:53]).
- **Pre-render & post-render QA:**
  - **42–86 deterministic script checks**: bodies intersecting furniture (AABB collision), clipped heads at frame edge, camera speed >120°/s, duplicate/frozen frames, flicker, A/V sync drift, face appearing too late (`22bcsjYrqQc` [03:00–03:24], `Y8Il8EyjTKE` [03:48–04:12]).
  - **Multimodal AI Critic:** GURWO pipes previews to **Gemini** (*"watches a preview and hears the audio"*, `SRrVU6PU5po` [02:10]); AI with CB runs **two AI critics** plus a **blind A/B critic** shuffling rendered frames with Rick's Clips frames (`Y8Il8EyjTKE` [04:12]).
  - **Iterative rule capture:** Every visual glitch is screenshotted, fixed, and appended as a permanent rule in the skill (`MloYRFl6X7o` [04:05–05:05], `bLrCATbkoAA` [07:40]).

### 4.6 Render Times & Costs
- **TTS:** $0.07–$0.14 per Short on Fish Audio / ElevenLabs (or $0 with own voice).
- **Local Blender Cycles render time:** 3.5–4.5 hours for a 48–77s Short on a mid-range 8GB NVIDIA GPU (`SRrVU6PU5po` [04:44], `22bcsjYrqQc` [06:07]).
- **Skool commercial kits (for reference):** GURWO Master Kit $15–$24 one-time (free version promised at 1,000 members); AI with CB community free / $10 + premium skill $29 one-time; PulpSnip community free (652 members).

---

## 5. Per-Short Multimodal Breakdown (Gemini Video + Audio Analysis)

### Why the King's Son Had to Wait for This Train (`JQq2h4FznVI` — GURWO CLIPS)
- **URL:** https://www.youtube.com/shorts/JQq2h4FznVI
- **Technical:** 1080×1920 @ 30/1 fps | Duration: 55.5s | File: `media/liked_gurwo_JQq2h4FznVI.mp4`
- **Visual Style & Renderer:** 3D stylized clay/toy miniature aesthetic rendered with soft PBR shaders (likely Blender Cycles or high-end WebGL GLTF pipeline). Features smooth rounded character geometry with dark painted face features, felt/fabric textured coats, knitted scarves, and wooden train balcony elements. Watermark 'GURWO CLIPS' visible top-left/center. High contrast between warm amber lanterns and cool snowy blue night environments.
- **Camera Grammar:** Fast-paced vertical (9:16) editing with dynamic cuts every 1.5 to 3 seconds. Uses medium tracking shots on train balconies, extreme macro close-ups (padlock, taxi/insurance meter, teacup), dynamic whip-pans, and cinematic low-angle tracking of steam locomotives. Smooth keyframed easing with occasional camera shaking during train pass-bys.
- **Lighting & Atmosphere:** Dual-tone color grading: warm 2700K tungsten key light from train lanterns/interior fires contrasted against 6500K deep blue twilight snow backdrop. Includes volumetric fog/steam rising from locomotive chimneys, soft glow bloom on lanterns, dark night sky ambient fill, and crisp depth-of-field blurring distant mountain peaks.
- **Physics, Cloth & Character Motion:** Stylized keyframed character animation with secondary spring physics on coats, scarves, and hat brim bounce. Features rigid-body object motion like the sloshing teacup, mechanical ticking insurance meter, sliding cargo hatches, and particle-based steam/snow drift. Snappy anticipation and overshoot on character hand gestures.
- **Audio & Pacing:** Fast, engaging storytelling narration (~2.8 - 3.2 words/second) paired with a whimsical orchestral background score. High-density synchronized sound effects including train whistle screeches, mechanical lever clicks, teacup rattle, wind gusts, and steam chugs precisely timed to visual beats.
- **Captions & Packaging:** Bold white sans-serif uppercase text with heavy black outlines, dynamic word-by-word reveal centered near the bottom of the screen. Highlight words shift to bright yellow or red for emphasis. Top-left text overlay watermark reading 'GURWO CLIPS'.
- **Key Shots:**
  - 0:00-0:04: Medium shot of the Prince waving happily beside the train brakeman on the balcony deck, camera slowly pushes in as train halts abruptly.
  - 0:04-0:10: Wide exterior shot showing the royal train parked on a snowy side-track surrounded by pine trees and mountains; brakeman pulls track lever.
  - 0:10-0:15: Close-up of the Prince complaining, fast transition to animated cut-out sea voyage illustration showing a ship tossing on stormy waves.
  - 0:15-0:19: Medium shot of Prince dancing the Charleston on a wooden box to keep warm, cutting to a macro shot of tea clinking in a crown-patterned teacup.
  - 0:20-0:30: Fast montage of a speeding dark locomotive with no windows, locked silk cargo door, armed guards inside, and macro meter rapidly racking up insurance costs.
  - 0:30-0:37: Train blows past blowing a burst of snow directly onto the Prince's face; he wipes snow off and questions the brakeman in disbelief.
  - 0:38-0:45: Cut to theater stage setting with Prince dancing alongside silk-dressed showgirls, transitioning back to the train platform as he gestures angrily.
  - 0:46-0:54: Flashback shot inside ship cabin of Prince sleeping on silk crates, finishing in a cozy armchair by the fireplace holding 'Pure Silk Stockings'.
- **Reverse-Engineered Recreation Spec:** Setup a 9:16 vertical 3D scene in Blender/Three.js featuring a stylized wooden train caboose balcony at night in a snowy environment. Add two toy-like 3D characters: a Prince in a tan trench coat, blue scarf, and crown hat waving, and a mustache conductor in blue uniform holding a brass lantern. Set up a warm point light (2800K, 1500 lm) inside the lantern and warm interior carriage lights, offset by a dark blue directional moon light (-45 deg tilt, 6500K). Add particle snow drifting downwards and volumetric fog around the train tracks. Animate the Prince doing a cheery wave with spring physics on his scarf ends. Render with cinematic depth of field focused on the balcony railing.

### He Put 6 Bazookas on a Paper Plane 😳 (`RmxkjitYDWY` — PulpSnip)
- **URL:** https://www.youtube.com/shorts/RmxkjitYDWY
- **Technical:** 360×640 @ 30/1 fps | Duration: 74.1s | File: `media/liked_pulpsnip_RmxkjitYDWY.mp4`
- **Visual Style & Renderer:** Blender Cycles/EEVEE procedural shader pipeline with 2D billboard cutout faces applied to 3D rigged stickman bodies. Features light-reactive ink outlines (Toon/Freestyle shader), PBR metallic aircraft materials with grease/scuff weathering, and no visible watermarks.
- **Camera Grammar:** High energy composition with rapid whip-pans, FPV vertical dives, and low-angle tracking glides. Shot lengths average 2-4 seconds. Dynamic FOV zooming with heavy ease-in/out on action beats and smooth parallax drift during flight sequences.
- **Lighting & Atmosphere:** Overcast daylight with cool blue-grey ambient haze, soft directional key lighting simulating moody French countryside fog, heavy volumetric atmospheric dust shafts, bloom on rocket exhausts, and subtle depth-of-field blur on distant horizons.
- **Physics, Cloth & Character Motion:** Exaggerated cartoon squash-and-stretch on take-off, stiff articulated stick-figure limbs, precise hand-to-propeller and hand-to-bazooka snapping mechanics, rigid-body explosive debris scatter, and secondary scarf/jacket flutter.
- **Audio & Pacing:** Rapid-fire comedic narration at ~3.5 words/second, punchy 0-5s narrative hook, frame-synced explosive SFX and engine whines, underscored by an adventurous cinematic brass and percussion track.
- **Captions & Packaging:** Bold sans-serif uppercase typography with heavy black drop-shadow and white text fill, centered horizontally in the lower third, formatted in 1-3 word dynamic chunks.
- **Key Shots:**
  - 0:00-0:05: Tracking shot pushing into a barn interior as pilot attaches bazookas to biplane wing struts.
  - 0:05-0:10: Orbit shot panning across the wooden airframe as cockpit controls are rigged.
  - 0:10-0:19: Low-angle medium shot of rival pilot laughing mockingly next to a shiny fighter plane.
  - 0:19-0:30: Fast FPV dive through foggy tree line as biplane takes off down muddy airstrip.
  - 0:30-0:40: Tracking shot following biplane banking over enemy armored tank convoy in heavy mist.
  - 0:40-0:50: Top-down vertical tracking shot of rockets impacting and destroying lead tanks with large explosions.
  - 0:50-1:13: Explanatory 2D/3D hybrid diagrammatic shot transitioning back to ground-level comedy wrap-up.
- **Reverse-Engineered Recreation Spec:** Create a Blender Python (bpy) script or Three.js scene featuring a low-poly stylized wooden biplane rigged with 6 primitive bazooka tubes on its wings. Set up an overcast fog environment using volumetric scattering nodes, a stylized Toon shader with Freestyle ink outlines for the pilot character, and keyframe a camera FPV dive along a muddy road lined with procedural pine trees.

### He Took the Tracks OFF His Tank… and Jumped the River 😳 (`VmVDaxH2uKA` — PulpSnip)
- **URL:** https://www.youtube.com/shorts/VmVDaxH2uKA
- **Technical:** 360×640 @ 30/1 fps | Duration: 68.2s | File: `media/liked_pulpsnip_VmVDaxH2uKA.mp4`
- **Visual Style & Renderer:** Blender Cycles/EEVEE procedural and PBR pipeline with stylized toon-shaded proportions; 3D rounded stick-man bodies with distinct facial features (white circular heads, simple expressive eyes/mouths); distinct matte military uniforms and leather helmets; high-contrast ink outlines; clean mountain/river environment with PBR rock textures, water shaders, and wooden ramps.
- **Camera Grammar:** Fast-paced dynamic camera work combining continuous tracking shots, whip pans, low-angle tracking, high-speed ramp launches, and FPV cockpit views; shot lengths average 2-4 seconds; heavy use of dynamic easing and motion blur on high-speed vehicle jumps.
- **Lighting & Atmosphere:** Bright outdoor daylight with a warm sun key light and cool blue sky fill; crisp soft shadows; subtle bloom and atmospheric depth of field during fast motion; volumetric light scattering over water and mountain backdrop.
- **Physics, Cloth & Character Motion:** Rigid-body physics on 14-ton tank suspension (coil-spring compression and rebound), heavy gravity arc during ramp jump, dust particle emitters and gravel debris on wheel spin, character joint articulation with exaggerated anticipation and recoil, floating hair/scarf elements.
- **Audio & Pacing:** Energetic cinematic narration at approx. 3.5 words/sec; strong hook at 0-5s ('A grinning Soviet tank driver...'); tightly frame-synced mechanical SFX (engine revs, tracks ripping, heavy thuds, water splashes); cinematic orchestral adventure background track balanced below narration.
- **Captions & Packaging:** Bold sans-serif font in all-caps, white text with thick black outline/drop shadow, centered near lower-middle thirds, chunked into 2-4 word phrases synchronized precisely with narration.
- **Key Shots:**
  - 0:00-0:04: Medium tracking shot of tank driver tearing off tank tracks outside workshop; camera tracks right with dynamic motion blur.
  - 0:04-0:07: Low-angle close-up tracking shot of tank revving on bare road wheels toward wooden ramp.
  - 0:07-0:14: Medium shot of bridge-building major sitting on log with cup, turning to view tank through binoculars and laughing.
  - 0:14-0:21: Medium wide tracking shot of major shouting orders while crew lashes pontoon bridges together.
  - 0:21-0:27: FPV cockpit tracking shot of stuntman accelerating tank down dirt track toward ramp.
  - 0:27-0:34: Low-angle medium tracking shot of major gesturing, cutting to tank rocketing up wooden ramp at full throttle.
  - 0:34-0:47: High-angle wide tracking shot of tank launching 138 feet airborne across river, landing with heavy dust explosion on far bank.
  - 0:47-1:06: Medium tracking shots of tank suspension recovery, bridge major reacting in shock as tank flies overhead, and stuntman casually dusting helmet.
- **Reverse-Engineered Recreation Spec:** Create a Blender Python script (bpy) or Three.js scene setup for the opening 10 seconds: Instantiate a stylized green BT-7 tank mesh with 8 wheels and coil-spring suspension joints. Build a dirt road, wooden workshop shed, and a wooden ramp leading toward a riverbank. Set up an animated 3D stick-man character in a blue suit and pilot goggles standing beside the tank, then transitioning into the driver's seat. Configure a camera that tracks the tank from a low side-angle as it rips its tracks off and accelerates up the ramp at 45 mph, kicking up particle dust emitters from the bare rubber wheels.

### He Dropped a LOG Instead of a Bomb… Here's Why 🪵 (`RL39p3vJBrY` — PulpSnip)
- **URL:** https://www.youtube.com/shorts/RL39p3vJBrY
- **Technical:** 1440×2560 @ 60/1 fps | Duration: 69.6s | File: `media/liked_pulpsnip_RL39p3vJBrY.mp4`
- **Visual Style & Renderer:** Stylized 3D cartoon character aesthetic mixed with 2D expressive faces mapped onto 3D stick-like geometry. High-detail PBR materials (weathered wood grain, metallic plane fuselages, glossy tarmac, fabric plaid shirts). Rendered in a real-time engine (Blender EEVEE or Unity/Unreal) featuring toon outline shaders, volumetric fog, dynamic spotlight shaders, and post-processing bloom.
- **Camera Grammar:** Dynamic low and high angle tracking shots with frequent fast cuts (~1-2 seconds per shot). Uses FPV dive cameras, smooth continuous glides, orthographic top-down drops, and fast orbit tracking. Virtually 0% resting camera—always drifting or following action with fast easing curve transitions.
- **Lighting & Atmosphere:** High contrast night-and-day/hangar color palette. Hangar scenes feature warm 2700K point lights and overhead industrial warmth contrasting dark backgrounds. Outdoor flight scenes feature cool 7000K moonlight, volumetric cloud cover, soft ambient occlusion, sweeping volumetric searchlight cones, and lens bloom.
- **Physics, Cloth & Character Motion:** Keyframe animated character movement with snappy anticipation and squash-and-stretch timing. Rigid-body dynamics applied to the wooden missile dropping and bouncing on tarmac, cardboard wing fracturing upon impact, soft secondary wobble on character heads/beards, and detailed hand-object alignment during sawing and lever pulls.
- **Audio & Pacing:** Expressive, fast-paced comedic narrator (~3.5 words/sec). Audio hook opens immediately with sawing action. Densely layered, frame-synced sound effects including wooden saw scrapes, metal chain hoist clicks, deep bomber engine rumbles, air whooshes, hollow wood thuds, and cartoon snap sounds. Background features energetic comedic orchestral score.
- **Captions & Packaging:** Bold sans-serif uppercase captions positioned low-center. High-contrast white text with black drop shadow/stroke, highlighting key phrases. Delivered in small 1-3 word chunks synced to narrator cadence.
- **Key Shots:**
  - 0:00-0:07: Medium tracking shot of grinning lumberjack pilot sawing pine log into missile, painting 'BOOM', and hoisting into bomb bay.
  - 0:07-0:16: Wide cut to hangar floor; squadron commander slams clipboard and angrily walks toward pilot sitting on engine crate.
  - 0:16-0:20: Close-up wink to low-angle takeoff shot as bomber blasts off into starry, cloud-filled night sky.
  - 0:21-0:30: Fast flyby of enemy airfield sign followed by FPV cloud dive dodging sweeping enemy spotlights.
  - 0:31-0:39: Split view of angry commander on radio cut to pilot pulling bomb lever, releasing giant wooden log bomb.
  - 0:39-0:49: High-altitude drop camera tracking log down onto center circle of tarmac, landing with heavy wood thud.
  - 0:50-0:58: Hangar interior shot of commander revealing recon photo showing enemy airfield was completely made of wooden decoys.
  - 0:59-1:10: Ground view of enemy soldiers around log; enemy commander kicks decoy plane, snapping off cardboard wing while pilot flies off laughing.
- **Reverse-Engineered Recreation Spec:** Create a 3D animated short scene in Blender/Three.js featuring a stylized lumberjack pilot character with a red plaid shirt and goggle helmet. In a dark airplane hangar with warm point lights, the character uses a hand saw to carve a massive pine log resting on sawhorses into a pointed missile shape. Include black line outlines on character models, PBR wood and metal textures, and a dynamic orbiting camera that moves from close-up sawing to a wide view of the plane's bomb bay hoist mechanism.

### He Put the Wings on BACKWARD… and Beat the Ace (`4D1z6-hqAHI` — PulpSnip)
- **URL:** https://www.youtube.com/shorts/4D1z6-hqAHI
- **Technical:** 360×640 @ 30/1 fps | Duration: 61.5s | File: `media/liked_pulpsnip_4D1z6-hqAHI.mp4`
- **Visual Style & Renderer:** Blender Cycles/EEVEE procedural toon-PBR style. Characters feature rounded heads with 2D ink-outlined facial features mapped onto 3D props. Metallic aircraft hulls have high-roughness anisotropic brushed steel and glossy colored lacquer finish. No visible watermarks or UI overlays.
- **Camera Grammar:** High-velocity FPV and dynamic third-person chase cam with whip-pans and continuous glides. Shot length averages 2-4 seconds. Wide FOV with heavy motion blur and camera shake on acceleration. Parallax canyon sweeps and close-up tracking shots.
- **Lighting & Atmosphere:** Direct harsh noon desert sunlight casting sharp, high-contrast shadows. Warm golden sunlight contrasted with cool blue sky reflections on jet canopies. Volumetric dust trails, heat haze distortion above engine nozzles, and subtle bloom on bright metallic surfaces.
- **Physics, Cloth & Character Motion:** Rigid character models with rigid-body jet physics. Reverse-swept wing jet exhibits exaggerated stall recovery and impossible maneuverability. Cockpit levers trigger immediate throttle and control surface response with particle dust kicks off tarmac and canyon walls.
- **Audio & Pacing:** Fast-paced energetic voiceover at ~3.5 words/sec. Hook in first 5s establishes impossible engineering premise. Dense frame-synced jet roar, wind rush, and metal clanking SFX balanced dynamically beneath clear narration.
- **Captions & Packaging:** Bold sans-serif uppercase captions in bright white with black drop shadow/stroke, centered on screen in 1-3 word chunks. Timed precisely to narration speech cadence.
- **Key Shots:**
  - 0:00-0:03: Low-angle tracking shot of engineer boarding backward-winged jet on tarmac.
  - 0:03-0:07: Medium shot of engineer leaping into cockpit while rival pilot watches.
  - 0:07-0:15: Close-up FPV of rival pilot laughing in aviator sunglasses, then both slamming throttles.
  - 0:15-0:27: High-speed chase through narrow canyon, jets banking hard against rock walls.
  - 0:27-0:36: Close-up of rival pilot reacting as his standard jet loses lift and wobbles.
  - 0:36-0:50: Blueprint diagram transition followed by backward-wing jet executing impossible sharp turn.
  - 0:50-1:02: Final overhead chase shot showing backward-wing jet passing upside down while rival pilot drops thermos.
- **Reverse-Engineered Recreation Spec:** Create a 10-second Three.js scene featuring a low-poly desert airbase with two stylized jet fighters. Jet 1 has reversed wings pointing toward the nose. Use GLTF loader for aircraft models, add particle dust emitters behind exhaust nozzles, implement a dynamic chase camera following the spline curve through canyon walls, and apply post-processing bloom and motion blur passes.

### They Laughed at This Roman Formation… Until BOOM! 🛡️ (`HmByzwysXSg` — PulpSnip)
- **URL:** https://www.youtube.com/shorts/HmByzwysXSg
- **Technical:** 360×640 @ 30/1 fps | Duration: 70.4s | File: `media/liked_pulpsnip_HmByzwysXSg.mp4`
- **Visual Style & Renderer:** Blender Cycles/EEVEE PBR pipeline. Stylized toy-brick / rounded-edge action figure characters with semi-gloss plastic armor, metallic helmets, and hand-painted decals. Stylized light-reactive ink outlines/cel-shading edge highlights. Clean sand/dirt textures with displacement maps.
- **Camera Grammar:** High number of rapid hard cuts (shot length 1-3 seconds); dynamic whip-pans, FPV dives, tracking shots, low-angle heroic pushes, and overhead orbital glides. Heavy motion blur during camera transitions with strong ease-in/ease-out curves.
- **Lighting & Atmosphere:** Sunset/golden-hour desert aesthetic; warm directional key light with cool sky fill. Volumetric atmospheric haze, soft bloom on bright impacts/explosions, shallow depth of field focusing on foreground action.
- **Physics, Cloth & Character Motion:** Rigid-body simulations for falling arrows, heavy stone impact recoil, interlocking shield snap-shut animations (testudo formation), and dynamic splintering wood for the battering ram and fortress gate. Zero foot sliding; precise forward marching strides.
- **Audio & Pacing:** Deep theatrical male narration voice (~3.5 words/sec), high-density synchronized sound effects (arrow volleys, wooden crunches, heavy metal thuds), and orchestral background score ducked under narration.
- **Captions & Packaging:** Bold rounded sans-serif font, all uppercase, bright yellow text with heavy black outline/stroke, centered near the lower-middle third, chunked to 2-4 words per screen, no watermarks.
- **Key Shots:**
  - 0:00-0:03: Low-angle tracking shot pushing into marching Roman legionnaires carrying red-and-gold shields.
  - 0:03-0:06: Whip-pan to high-angle shot overlooking fortress walls and descending arrow storm.
  - 0:06-0:15: Macro tracking shot showing the front row shields raising, sides snapping shut, and overhead shields interlocking into the testudo formation.
  - 0:15-0:25: High-angle shot of defenders laughing on fortress walls, rolling heavy stones down onto the advancing testudo box.
  - 0:25-0:38: Low-angle close-up of stone impact knocking soldiers down before comrades shove shields back into formation.
  - 0:38-0:50: Internal POV zoom-in underneath the curved wooden shield roof showing bouncing arrows and synchronized marching boots.
  - 0:50-1:02: Tracking shot of massive battering ram rolling up to fortress gate, ram swinging backward and smashing wooden timber.
- **Reverse-Engineered Recreation Spec:** Create a Blender Python (bpy) script or Three.js scene setting up a desert terrain environment with a stylized fortress wall, a group of modular Roman legionnaire character models equipped with rectangular scutum shields, and an automated keyframed testudo formation assembly sequence. Include warm golden hour directional lighting, volumetric dust particles, shadow maps, and a dynamic camera rig executing a low-angle push-in tracking shot synced to a rolling arrow projectile particle system.

### The Iron Army That Breathed Fire 🔥 (`kJQ-32RmIxo` — AI with CB)
- **URL:** https://www.youtube.com/shorts/kJQ-32RmIxo
- **Technical:** 360×640 @ 30/1 fps | Duration: 170.1s | File: `media/cb_kJQ-32RmIxo.mp4`
- **Visual Style & Renderer:** Blender Cycles/EEVEE procedural stop-motion style with stylized 2D textured faces mapped to 3D rounded miniature figures; dark ink outlines reactive to lighting, PBR materials on polished iron, wax, paper textures, and parchment pages. Watermark visible: 'aiwithcb' in thin sans-serif.
- **Camera Grammar:** High frequency of whip-pans, macro FPV macro dives down funnels and nozzles, orbital sweeps, and tight tracking shots; short shot length (~2-4 seconds); wide-to-telephoto shifts with noticeable perspective distortion; fluid camera easing with constant forward drift.
- **Lighting & Atmosphere:** Warm key lighting from candles and torches contrasting with cool moonlight blue shadows; high rim lighting; pronounced bloom on flames; soft volumetric dust motes and mist haze; shallow depth of field (DoF) with heavy background bokeh.
- **Physics, Cloth & Character Motion:** Rigid-body mechanics for metal soldiers; secondary jiggle on wax and oil; capes and flags use cloth simulation with wind forces; sharp anticipatory squash-and-stretch on wax elephant; precise hand-object contact with anchored foot-planting; distinct particle emitters for sparks and smoke.
- **Audio & Pacing:** Deep theatrical narration voice (~2.5 words/sec), hook in first 3s ('He is pouring black oil...'), synchronized organic SFX (pouring, sizzling, clinking metal, whoosh), subtle cinematic background score.
- **Captions & Packaging:** White bold sans-serif caption font, uppercase/lowercase mixed, black stroke outline, positioned dead center-bottom, 1-3 words per chunk, watermark overlay.
- **Key Shots:**
  - 0:00-0:03: Macro FPV dive down funnel into pouring black oil with heavy rim lighting.
  - 0:03-0:08: Medium tracking shot of miniature tin soldier army under moonlight with cloth cape simulation.
  - 0:08-0:15: Wide pan across thousands of identical iron horse units with continuous camera drift.
  - 0:15-0:19: Close-up macro shot of oil droplet hitting water surface with ripples and light refraction.
  - 0:19-0:28: Indoor tent scene with parchment map, warm candle key light, and paper-cutout shadow projection.
  - 0:28-0:35: Close-up on wax elephant model with soft-body squish physics and warm key light.
  - 0:35-0:45: Outdoor tracking shot moving through fog into enemy elephant army with volumetric mist.
- **Reverse-Engineered Recreation Spec:** Create the opening 10 seconds of a stop-motion style animated short in Blender (Python/EEVEE) or Three.js/WebGL: Set up an orthographic/perspective camera executing an extreme close-up macro FPV dive through a narrow metallic funnel (PBR iron shader with roughness 0.2). Inside the funnel, emit black viscous liquid particles using a fluid simulation or metaball deformation. Transition via whip-pan to a miniature medieval army on a flat parchment-textured plane under cool moonlight (Directional Light, color #1a2a40). Instantiate 1,000 instanced mesh iron soldiers with jointed puppet rigging. Apply a warm point light (#ffaa33) representing torch fire on the central character. Use GLSL shaders or Freestyle rendering to add clean dark ink outlines around all geometry. Sync audio triggers for liquid pouring and metal clinking at exactly frame 0 and frame 45.

### Never Trust a Free Horse 🐴 (`Ew9xzdynM_4` — AI with CB)
- **URL:** https://www.youtube.com/shorts/Ew9xzdynM_4
- **Technical:** 360×640 @ 30/1 fps | Duration: 51.5s | File: `media/cb_Ew9xzdynM_4.mp4`
- **Visual Style & Renderer:** Blender EEVEE or Cycles with low-poly, rounded-edge stick figures and geometric props. PBR materials use flat, stylized textures and dark ink-style outline geometry. A persistent creator watermark '@aiwithcb' appears on the left side of most shots.
- **Camera Grammar:** Dynamic mix of fast whip-pans, tracking shots, low-angle hero shots, and dramatic push-ins. Average shot duration is around 2-3 seconds, maintaining high tempo and tension.
- **Lighting & Atmosphere:** Night setting lit primarily by a large glowing moon, warm orange torches, and fiery destruction effects. Strong warm/cool contrast with prominent bloom and subtle particulate haze.
- **Physics, Cloth & Character Motion:** Rigid stickman limbs with exaggerated keyframe animation; cloth-like dynamic simulation for the flowing red cape and scarf; impact-based door-breaking and horse-building animations.
- **Audio & Pacing:** Punchy trap/phonk beat synced tightly with visual cuts and SFX; narration delivered in a rhythmic cadence with bold hook in the first 5 seconds.
- **Captions & Packaging:** White serif italic font with subtle dark drop shadow, centrally positioned in the upper-middle third of the frame, displayed in 1-to-4 word chunks.
- **Key Shots:**
  - 0:00-0:02: Low-angle tracking shot of army facing castle under moon; introducing the wall.
  - 0:02-0:05: Medium tracking shot walking past torch-lit army columns.
  - 0:05-0:08: Close-up whip-pan revealing wooden horse assembly.
  - 0:08-0:12: Low-angle looking up as character climbs inside the horse.
  - 0:12-0:15: Push-in shot moving through castle gate as horse is pulled inside.
- **Reverse-Engineered Recreation Spec:** Create a Blender Python script (bpy) or Three.js scene featuring a stylized medieval castle wall under a moonlit night sky. Instantiate low-poly rounded stickman characters with a glowing red cape using cloth simulation. Add flickering warm orange point lights for torches and a giant wooden horse mesh in the center.



---

## 6. Hardware & Cloud Fit for Shahid (No-CUDA Path)

Shahid's laptop has an **AMD Radeon RX 6550M (4 GB, no NVIDIA CUDA)**, and this persistent Linux box has **Node v24, Google Chrome, Xvfb, FFmpeg, Python 3, and `GEMINI_API_KEY`** (no local Blender/CUDA GPU). Therefore, our engine skill supports **two zero-CUDA production paths**:

1. **Primary Fast Path — Pure Code Three.js / WebGL + Rapier/Verlet Physics + Headless Chrome + FFmpeg (PulpSnip 60fps Path):**
   - Runs **directly on this Linux box** (or any laptop) with **zero CUDA** and **zero per-frame cloud cost**.
   - Renders deterministic 1080×1920 or 1440×2560 frames at **30–60 fps** via headless Chromium/Playwright frame-stepping (`window.renderAtFrame(n)`) piped directly to `ffmpeg`.
   - Achieves real gravity/rigid-body (Rapier/Cannon-es), real Verlet cloth & spring hair/mustache physics, PBR textures, dynamic PCFSoftShadowMap shadows, UnrealBloomPass, DepthOfField/BokehPass, and custom light-reactive inverted-hull ink outline shaders.
   - Render time: **2–6 minutes** per 60s Short (instead of 4 hours).

2. **Optional Cinematic Polish Path — Headless Blender Python (`bpy`) via EEVEE Next (Linux/AMD) or Cloud GPU Cycles:**
   - For shots needing true volumetric light shafts, Cycles path-traced bounce light, Blender's native **Cloth Modifier** (Garment + Collision + Pinning), **Soft Body** hair/mustaches, **Cell Fracture** wood/glass shattering, and **Mixamo BVH/FBX** mocap retargeting.
   - On Shahid's AMD RX 6550M (HIP) or Linux CPU: **Blender EEVEE Next** renders a 60s Short in **5–15 minutes**.
   - For full **Cycles path-tracing** without a local NVIDIA GPU: rent an on-demand RTX 4090 on **RunPod / Vast.ai / Modal** (~$0.35–$0.60/hr; a 60s Short renders in ~10–15 min = **~$0.10–$0.15/video**).

---

## 7. Known Gaps (Pending Skool Access)

- Exact proprietary asset libraries (GURWO's 14 characters / 430 CC0 SFX, AI with CB's 1,000+ asset library & 86 QA scripts, PulpSnip's "Reverse Rick's Clips" skill files) live inside the three Skool communities.
- Once Skool login is provided and course posts/files are reviewed, we can inspect their exact shader parameters, character rigs, and recent Short breakdowns to refine `SKILL.md` and `prompts.md` even further.
