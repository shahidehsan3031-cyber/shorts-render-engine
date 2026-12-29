# Clone Engine Rules (Mistakes -> Lessons Learned)

Every technical or visual mistake discovered while cloning `RmxkjitYDWY` from scratch in headless Blender Python is recorded here as a reusable rule.

---

### Rule 1: Extracting `.tar.xz` archives on minimal Linux containers
- **Mistake:** Ran `tar -xf blender-4.3.2-linux-x64.tar.xz`, which failed with `xz: Cannot exec: No such file or directory`.
- **Why it happened:** Minimal Linux containers often omit the `xz-utils` CLI binary even though Python 3's standard library includes `lzma` + `tarfile`.
- **Rule for next time:** Always extract `.tar.xz` in headless environments with `python3 -c "import tarfile; tarfile.open(path, 'r:xz').extractall(dest)"` instead of assuming `xz` is installed.

### Rule 2: Gemini Pro free-tier rate limits on full-video analysis
- **Mistake:** Calling `gemini-3.1-pro-preview` directly without fallback hit HTTP 429, and `gemini-2.5-pro` returned 404 on the v1beta endpoint.
- **Why it happened:** API keys on free/standard tiers have tight RPM/TPM quotas on Pro preview models, and model IDs change rapidly.
- **Rule for next time:** Always query `/v1beta/models` first or maintain an ordered fallback chain (`gemini-3.1-pro-preview` -> `gemini-3-flash-preview` -> `gemini-2.5-flash`) and reuse already-uploaded Gemini File URIs across retries.

### Rule 3: Cycles Inverted-Hull Solidify Outline turned meshes solid black (Iteration 1)
- **Mistake:** Every character mesh and prop with `add_ink_outline()` rendered solid pitch-black in Iteration 1.
- **Why it happened:** Two compounding Cycles bugs: (a) `Solidify` with `use_flip_normals=True` flips the outer shell normals inward, so the front of the shell has `Backfacing=1` while the silhouette rim has `Backfacing=0` — wiring `Backfacing -> Mix(Transparent, Emission)` painted the front black instead of transparent; (b) the outer Solidify shell also blocked shadow rays onto the inner mesh.
- **Rule for next time:** For Cycles inverted-hull outlines, wire `Math(MULTIPLY, IsCameraRay, Math(SUBTRACT, 1.0, Backfacing))` into `MixShader(Transparent BSDF, Ink Emission)`. That makes front faces transparent, back-silhouette rims crisp matte ink, and eliminates shadow-ray occlusion on the inner mesh.

### Rule 4: World Volume Scatter turned HDRI sky & scene pitch black (Iteration 1, Shot 3)
- **Mistake:** Shot 3 (Treetop Flight) rendered completely black when `fog_density=0.015` was connected to the World Volume output.
- **Why it happened:** In Cycles, a World Volume Scatter extends to infinity; an HDRI environment light lives at infinity, so infinite fog attenuates 100% of environment lighting to zero.
- **Rule for next time:** Never attach `Volume Scatter` to the World shader when using an HDRI or Sun lamp. Always use a **finite bounding mesh** (e.g. a 60m×60m×30m `MistBox` cube) with `Volume Scatter` or compositor Mist Pass for atmospheric fog.

### Rule 5: Manual `BONE` parenting offset every character limb by `bone.length` (Iteration 1)
- **Mistake:** Head, torso, arms, shorts, and scarf floated apart with visible gaps between body segments.
- **Why it happened:** In Blender, `obj.parent_type = 'BONE'` anchors child transforms at the **bone TAIL**, not the bone head. Computing `matrix_parent_inverse = (arm.matrix_world @ pb.matrix).inverted()` ignored the tail translation `Matrix.Translation((0, pb.length, 0))`.
- **Rule for next time:** Always include the tail offset when setting `BONE` parenting in Python: `tail_mat = arm.matrix_world @ pb.matrix @ Matrix.Translation((0, pb.length, 0)); obj.matrix_parent_inverse = tail_mat.inverted()`.

### Rule 6: Single-cone trees and untextured primitives read as toy blocks (Iteration 1)
- **Mistake:** Background pine trees were single smooth cones, wood planks lacked grain variation, and the Piper L-4 lacked cockpit glass/struts and fuselage taper.
- **Why it happened:** Used bare geometric primitives without procedural grain/color-ramp shaders or multi-part silhouettes.
- **Rule for next time:** Build multi-tiered jagged pine trees with trunks, add procedural `Noise -> ColorRamp` wood-grain/mud/metal weathering to PBR shaders, and model recognizable hero-prop silhouettes (tapered nose, open cockpit frame with glass, stenciled fuselage markings).

### Rule 7: Cloth-sim scarf must be anchored cleanly after fixing bone parenting (Iteration 1)
- **Mistake:** The cloth scarf was not clearly visible draping over the chest/shoulder in Iteration 1.
- **Why it happened:** Bone-tail parenting offset shifted the scarf away from the neck collar, and its initial strip faced edge-on to the camera.
- **Rule for next time:** Position the scarf strip slightly forward (`-Y`) over the left/right collarbone with clear width (0.16m) and length (0.55m), pin the top 3 vertex rows to the collar, add `Collision` to the jacket/torso, and verify wind-blown folds in the preview render.


### Rule 8: Never guess UV-sphere seam angles for 2D character faces (Iteration 2)
- **Mistake:** Character heads rendered completely blank white because the UV-sphere face texture faced `+Y` (back of head) instead of `-Y` (camera).
- **Why it happened:** Blender's `primitive_uv_sphere_add` places `u=0.5` at `+X`, so rotating by `+90°` turned the face away from `-Y`.
- **Rule for next time:** Map 2D facial expressions using **Object-coordinate planar projection** onto the `-Y` front hemisphere (masked with `y < 0`), centered at `(0.5, 0.5)` via a `Mapping` node. This guarantees crisp, distortion-free faces pointing straight toward `-Y` regardless of UV seams.

### Rule 9: Cloth-sim scarves pinch if spawned inside the body collision margin (Iteration 2)
- **Mistake:** The cloth-simulated scarf pinched into a thin crumpled strip on Charlie's and Captain's chests.
- **Why it happened:** The scarf strip started at `y = -0.185`, overlapping `JacketCollision` (`thickness_outer = 0.025`), and `bending_stiffness = 0.5` was too floppy.
- **Rule for next time:** Spawn the scarf clearly outside the jacket collision margin (`y = -0.22`), tilt it slightly outward (`-10°`), raise `tension_stiffness = 28` and `bending_stiffness = 2.5`, and add `Subdivision Surface` before `Solidify` for smooth woven fabric folds.

### Rule 10: Cylindrical sleeves need spherical shoulder/elbow joint caps (Iteration 2)
- **Mistake:** Rotating `upper_arm` exposed sharp flat cylinder caps sticking out of the Captain's jacket shoulders.
- **Why it happened:** Rigid cylinder segments leave visible corners when articulated at joints.
- **Rule for next time:** Always add rounded joint spheres at shoulders and elbows, and bevel/round the torso jacket cylinder caps.

### Rule 11: AgX color management desaturates and brightens pale linear albedos (Iteration 2)
- **Mistake:** Wood planks, tan aviator jacket, olive bazookas, and leather helmet looked washed-out beige/pastel instead of rich vintage war-film tones.
- **Why it happened:** Blender 4.3's `AgX` view transform compresses highlights and lifts midtones; high-value RGBs (`0.5–0.7`) look pastel under strong HDRIs.
- **Rule for next time:** Use deeper, richer linear albedos (0.12–0.38 range for wood, leather, olive metal, navy wool), keep ambient HDRI strength moderate (`0.35–0.65`), and drive drama with directional warm/cool key lights.

### Rule 12: Hero aircraft need cockpit framing, landing-gear struts, and a motion-blurred prop disc (Iteration 2, Shot 3)
- **Mistake:** Shot 3 framed the blunt engine nose straight-on with floating wheels and a static wooden plank propeller.
- **Why it happened:** Camera was positioned directly ahead of the nose, wheels lacked struts, and a static blade has no sense of 2000 RPM rotation.
- **Rule for next time:** Connect wheels to the fuselage with V-struts, replace static blades in flight shots with a translucent radial-blur propeller disc, and frame flying aircraft at a 3/4 cockpit side angle so the pilot and wing bazookas read clearly.

### Rule 13: Held props must be bone-parented to `hand.L/R`, never floating in world space (Iteration 2, Shot 4)
- **Mistake:** In the diagram shot, Charlie's raised hand covered his own face while the wooden pointer stick floated disconnected across the tank diagram.
- **Why it happened:** Arm rotation angles weren't tuned to clear the head, and the pointer stick was placed in world space instead of parented to `hand.L`.
- **Rule for next time:** Always parent held props (pointer sticks, wrenches, weapons) to the character's `hand.L` or `hand.R` bone so pose and prop stay locked together.

### Rule 14: Foreground framing props must clear character bounding boxes (Iteration 2, Shot 1)
- **Mistake:** The lowest foreground bazooka tube clipped directly through Charlie's torso.
- **Why it happened:** Placed foreground bazookas at `y = -0.45..0.30` overlapping Charlie's body plane at `y = 0.0`.
- **Rule for next time:** Keep foreground framing props strictly in front of the character plane (`y <= -0.60`) and offset laterally (`x >= 0.45`) so they create depth parallax without intersecting the character.


### Rule 15: `bpy.data.images.new()` + `pack()` does not reliably flush to Cycles in headless Blender (Iteration 3)
- **Mistake:** Character faces rendered blank white even after switching to Object-space `-Y` projection.
- **Why it happened:** Procedurally filled `bpy.data.images.new()` buffers packed in memory without saving to disk can render blank/unflushed in headless Cycles, and low-res bitmaps blur on close-ups.
- **Rule for next time:** Build facial expressions (`determined`, `laughing`, `smirk`, `pointing`, `stern`) as **modular 3D-layered curved face decals** (eyes, white specular pupils, expressive eyebrows, open mouth/teeth/tongue) flush against the `-Y` surface of the blank white head sphere, parented to the `head` bone. They are resolution-independent, zero-bug in headless Cycles, and support instant layer swapping.

### Rule 16: Seated cockpit pilots must bend knees inside the hull (Iteration 3, Shot 3)
- **Mistake:** Charlie's stickman legs and boots poked out beneath the bottom of the Piper L-4 fuselage.
- **Why it happened:** Placed a standing rig inside the cockpit without flexing `thigh.L/R` and `shin.L/R`.
- **Rule for next time:** Whenever seating an NPC in a cockpit or vehicle, rotate `thigh.L/R` forward `-85°` and `shin.L/R` back `+80°` (or hide lower-leg layers inside enclosed hulls) and check belly clearance in preview.

### Rule 17: Verify bone local-axis sign when raising arms toward screen-right (Iteration 3, Shot 4)
- **Mistake:** Positive Z rotation on `upper_arm.L` swung the left arm inward across the chest instead of outward toward the tank diagram.
- **Why it happened:** On a character facing `-Y`, `+X` is screen-right (character's left); rotating around local Z with positive angle adducts the arm inward.
- **Rule for next time:** Use negative Z / forward X Euler angles to abduct `upper_arm.L` outward toward `+X`, and always inspect a single-frame pose check before animating.
### Rule 18: Check reference vehicle/aircraft facing direction against world axes before locking camera
- **Mistake:** In `captain_iter1`, rotating the P-51 Mustang to `-148°` put the propeller behind the Captain's left shoulder instead of right-front; in `flight_iter1`, the Piper L-4 banked up-left instead of down-right.
- **Why it happened:** Building an aircraft with nose along `+X` and rotating visually in memory without checking where the nose and wing vectors project into screen space.
- **Rule for next time:** Define every hero vehicle's forward axis explicitly (`+X = nose`) and verify screen-space projection (nose right-front = `-38°` yaw for `captain`; nose down-right + camera `+14°` Dutch roll for `flight`) on Iteration 1.

### Rule 19: Never apply scale before using `Object` coordinates in a `QUADRATIC_SPHERE` volumetric shader
- **Mistake:** In `explosion_iter3`, the volumetric rocket exhaust ellipsoids vanished while the unscaled distant fireball rendered cleanly.
- **Why it happened:** Calling `bpy.ops.object.transform_apply(scale=True)` baked the stretched ellipsoid scale into mesh vertices, shifting `Object` coordinates out of the unit sphere `[0..1]` expected by `ShaderNodeTexGradient(QUADRATIC_SPHERE)` (and pushing the plume trail behind the camera frustum).
- **Rule for next time:** Use `Generated` coordinates (remapped `(0..1) -> (-1..1)`) for stretched volumetric fire/smoke domains, OR keep object scale unapplied when driving `QUADRATIC_SPHERE` from `Object` coordinates.

### Rule 20: Pure procedural Python primitives hit a hard ~4.5/10 ceiling against PulpSnip's authored look
- **Mistake:** Iterating geometry tweaks, lighting, and compositor grades on `hangar` (4.0 → 4.5 → 4.5), `captain` (4.2 → 4.2), `flight` (4.2 → 4.2), and `explosion` (4.2 → 4.2) raised composition to 6/10 while materials, character face, and environment plateaued at 3–4/10.
- **Why it happened:** PulpSnip's signature look relies on five things pure code primitives cannot fake well: (1) authored high-detail 3D GLB props/foliage (real pine branch cards/particles, detailed riveted P-51/Piper meshes, wooden hangar planks), (2) 2D vector/alpha-mapped expression & viseme face sheets rather than 3D extruded facial bars, (3) painterly PBR weathering/grunge/chipped-paint/decal texture maps (`"W"` insignia, `"PAPER KITE"` hand-painted stencil, wet mud roughness maps), (4) baked OpenVDB / Mantaflow volumetric fire & smoke plumes, and (5) camera/object motion blur + custom light-reactive cel/outline shaders.
- **Rule for next time:** Use headless Blender Python for **rigging, modular NPC layering, camera/blocking, cloth/rigid-body physics, lighting, and batch rendering**, and pair it with a reusable **authored CC0/Poly Haven/Sketchfab GLB asset library + 2D PNG face-sprite library + baked VDB VFX pack** to break past 4.5/10 toward 9–10/10.

---

### Rule 21: Apply cartoon ink outlines ONLY to hybrid characters — never to photoreal world/vehicle meshes
- **Mistake:** Early clones outlined the aircraft, props, and background similarly to the character, destroying the signature PulpSnip visual contrast.
- **Why it happened:** Forensic look-dev (`LOOKDEV.md`) proved PulpSnip uses a **photorealistic PBR world** (Megascans/Unreal/Poly Haven-grade mud, trees, riveted metal, overcast GI, shallow DOF) paired with **stylized hybrid characters** (blank 3D rounded-cube head + 2D crisp face sprite + 6–7 px dark navy outlines + realistic PBR costume layers).
- **Rule for next time:** Never attach inverted-hull or Grease Pencil outlines to environments, foliage, or hero vehicles; restrict 6–7 px dark ink outlines strictly to the hybrid characters.

### Rule 22: Account for vertical 9:16 `sensor_fit='AUTO'` horizontal FOV when placing hero vehicles
- **Mistake:** In `captain_iter1`, the P-51 Mustang nose spinner and entire 4-blade propeller were cropped completely off the right edge of the frame.
- **Why it happened:** In Blender, `sensor_width=36mm` on a vertical 540×960 frame applies to the **longest** dimension (height), making the effective horizontal sensor width only `20.25mm` (horizontal half-FOV = `17.06°` at 33mm lens — barely `3.77m` wide at `6.15m` depth).
- **Rule for next time:** Compute exact horizontal frustum width `2 * d * (sensor_w * aspect / (2 * lens))` before placing hero vehicles or wide wingspans.

### Rule 23: World-shader procedural clouds need `Scale = 7–14` (not `2–4`) to resolve inside a narrow vertical camera frustum
- **Mistake:** In `captain_iter2`–`iter4`, procedural sky clouds rendered as uniform flat gray haze (`sky dE = 8.95`).
- **Why it happened:** `TexCoord.Generated` in a World shader outputs unit ray vectors that vary by only `~0.3` across a 33mm vertical FOV, so `Noise(Scale=2.1)` samples less than one single noise lobe.
- **Rule for next time:** Use `Scale = 7.5–13.5`, `Detail = 9–10`, and low `Distortion (0.10–0.15)` on World sky clouds, and keep finite `MistBox` haze volume heights capped below the treeline (`z <= 4.5m`) so mist never washes out upper clouds.

### Rule 24: Don't multiply cool blue onto already-desaturated dirt/mud PBR maps under overcast HDRIs
- **Mistake:** In `captain_iter1`–`iter2`, Poly Haven `brown_mud_03` rendered like cold blue-gray slate asphalt (`ground dE = 15.92`).
- **Why it happened:** Overcast sky HDRIs already flood diffuse ground with cool 6500K blue light; multiplying the albedo by cool blue double-shifts earthy mud into cold gray.
- **Rule for next time:** Preserve or gently warm earthy mud albedos (`Saturation 0.8–1.0`) in the material shader and let the overcast HDRI + Compositor cool split-tone create the war-film steel-blue shadows naturally.

### Rule 25: Solid triangular foliage cards still read as toy cones — paint open sky gaps between horizontal spruce boughs
- **Mistake:** In `captain_iter1`–`iter2`, alpha pine cards painted as dense green triangles still looked like sharp geometric cones.
- **Why it happened:** Silhouettes against a bright overcast sky are judged primarily by negative-space sky gaps between irregular horizontal branches.
- **Rule for next time:** Paint conifer foliage cards with **distinct horizontal drooping bough tiers separated by transparent sky gaps** (or use lightweight photogrammetry conifer GLBs under 20MB; avoid 500MB+ geometry-node baked GLTF bins like Poly Haven's raw `fir_tree_01`/`pine_tree_01`).

### Rule 26: Use shader-masked painted stripes and flush alpha decals instead of floating overlay boxes on aircraft
- **Mistake:** Separate white tip cubes on propeller blades stuck out as boxy diamonds, and cylindrical UV mapping hid the fuselage `"W"` insignia on the wrong flank.
- **Why it happened:** Separate geometry clips or catches inconsistent rim specular, while cylinder UVs depend on ring start angle.
- **Rule for next time:** Drive propeller tip bands directly from object-local radial `Z` via a `ColorRamp(CONSTANT)` in the blade shader, and place fuselage squadron insignia on dedicated flush alpha-masked decal planes (`visible_shadow = False`).

### Rule 27: Cycles centered rotational motion blur requires keyframes straddling the rendered frame (`frame 0 -> 2` for frame 1)
- **Mistake:** Keyframing the spinning propeller at frames `1 -> 2` while rendering frame 1 produced zero motion blur in `captain_iter5`.
- **Why it happened:** Cycles defaults to `motion_blur_position = 'CENTER'`, sampling `[frame - shutter/2, frame + shutter/2]`; without velocity before frame 1, interpolation clamps flat on the leading half.
- **Rule for next time:** Always keyframe moving props (propellers, wheels, walking limbs) symmetrically across `frame - 1` and `frame + 1` (e.g. `-6.5°` at frame 0, `+6.5°` at frame 2 when rendering frame 1).

### Rule 28: Run headless Blender with `--factory-startup` and verify AgX look enum names per Blender version
- **Mistake:** Starting Blender without `--factory-startup` loaded slow third-party addons (Rokoko, Blendkit, StableGen), and `"AgX - Medium Contrast"` threw a `TypeError` in Blender 4.5.17 LTS.
- **Why it happened:** Blender 4.5.17 LTS exposes `AgX - Base Contrast`, `AgX - Medium High Contrast`, `AgX - Punchy`, etc., and user-installed addons add startup latency and network retries.
- **Rule for next time:** Always invoke headless renders with `--factory-startup` and use `"AgX - Medium High Contrast"` or `"AgX - Base Contrast"`.

### Rule 29: Blender 5.3+ removes `scene.node_tree` and `CompositorNodeMixRGB`; use `scene.compositing_node_group` and `ShaderNodeMix` with typed RGBA socket lookup
- **Mistake:** Blender 5.3.1 raised `AttributeError` / `Node type CompositorNodeMixRGB undefined`, and `cb.lift/gamma/gain` silently no-oped inside `try/except`, causing V3 Iter 4–5 palette Delta-E to drift from 2.15 to 10.48–11.29.
- **Why it happened:** Blender 5.3 migrated compositing to `CompositorNodeTree` node groups (`scene.compositing_node_group`) and unified mix nodes into `ShaderNodeMix`, which exposes duplicate `"A"`/`"B"` sockets (Float and RGBA).
- **Rule for next time:** Always create a `CompositorNodeTree`, assign `scene.compositing_node_group`, use `ShaderNodeMix(data_type='RGBA')` with explicit socket-type lookup (`s.type == 'RGBA'`), and never swallow compositor grade failures in a silent `except`.

### Rule 30: Exclude background environment meshes from Grease Pencil Line Art and add Line Art AFTER stepping cloth sim frames
- **Mistake:** V3 Iter 1 hung for >6 minutes during the 24-frame cloth simulation loop because Grease Pencil `LINEART` raycasted 35M instanced Poly Haven tree triangles on a single CPU thread 24 times.
- **Why it happened:** `GreasePencilLineartModifier` evaluates scene-wide occlusion against all scene meshes on every `frame_set()` call unless non-character meshes are excluded.
- **Rule for next time:** Set `obj.lineart.usage = 'EXCLUDE'` on every `WorldEnv` mesh, decimate multi-million-poly scanned background trees before instancing, and create the `LINEART_COLLECTION` Grease Pencil object only *after* the cloth sim `frame_set` loop completes (dropped sim + render from >6m hang to 0.3–0.6s sim + 15–26s render).

### Rule 31: Blender 5.3 Grease Pencil v3 Line Art uses `m.radius`, not `m.thickness`
- **Mistake:** Setting `m.thickness = 16` on `GreasePencilLineartModifier` crashed Blender 5.3.1 with `AttributeError`.
- **Why it happened:** Grease Pencil v3 (Blender 4.3+/5.x) replaced pixel `thickness` on Line Art modifiers with world-space stroke `radius`.
- **Rule for next time:** Set `m.radius = 0.0038` (at ~3.5m camera distance, 540×960) for crisp ~3–4 px interior and contour ink lines on the `Character` collection.

### Rule 32: Cycles solidified backface ink outlines MUST gate on `Is Camera Ray * (1 - Backfacing)` or the outer hull casts a solid black shadow over the entire character
- **Mistake:** V3 Iter 1–3 rendered the Captain as a pitch-black silhouette even after swapping `Backfacing` polarity.
- **Why it happened:** `mat.use_backface_culling` is EEVEE-only; and in Cycles, a flipped-normal solidified shell using `Backfacing` alone still blocks Shadow, Diffuse, and AO rays from reaching the inner character mesh.
- **Rule for next time:** Multiply `LightPath.Is Camera Ray` by `(1 - Geometry.Backfacing)` into `MixShader(TransparentBSDF, Emission)` so non-camera rays pass cleanly through the outline shell and the character receives 100% real GI and lighting.

### Rule 33: glTF imports set `rotation_mode = 'QUATERNION'` — switch to `'XYZ'` before keyframing `rotation_euler` for Cycles motion blur
- **Mistake:** Keyframing `Propeller.rotation_euler` across frames `23..25` on imported `angels_mustang.glb` produced zero motion blur in V3 Iter 4.
- **Why it happened:** Blender's glTF importer defaults every object to `rotation_mode = 'QUATERNION'`, so `rotation_euler` f-curves are ignored during evaluation.
- **Rule for next time:** Always set `obj.rotation_mode = 'XYZ'` on glTF-imported moving parts (propellers, wheels, limbs) before inserting `rotation_euler` keyframes, and animate native parent empties (like `Propeller`) rather than reparenting children with baked offsets.

### Rule 34: Headless Blender 5.3 Grease Pencil Line Art on `ubuntu-latest` GitHub Actions requires `libegl1`, `libgl1-mesa-dri`, and `xvfb-run` with `LIBGL_ALWAYS_SOFTWARE=1`
- **Mistake:** First GitHub Actions render run (`52607219348`) aborted with exit code 134 (`Couldn't open libEGL.so.1`).
- **Why it happened:** Grease Pencil v3 Line Art uses an offscreen EGL/OpenGL context even when Cycles renders on CPU.
- **Rule for next time:** On Linux CI runners without GPU drivers, install `libegl1 libgl1 libgl1-mesa-dri libx11-6 libxi6 libxkbcommon0 libsm6 xvfb` and invoke Blender under `LIBGL_ALWAYS_SOFTWARE=1 xvfb-run -a`. Output is visually identical to local renders.

### Rule 35: Decimating scanned conifer trees below `0.15` strips needles into bare twigs; keep `>= 0.16` and verify full file writes when editing long Python scripts
- **Mistake:** Decimating Poly Haven `fir_sapling_medium` to `0.035` turned lush conifers into bare winter sticks in Iter 1; and partial file reads truncated `if __name__ == "__main__":` in an intermediate Iter 6 push.
- **Why it happened:** High-poly needle cards collapse first under aggressive decimation; and slicing a script read with a line limit drops the tail.
- **Rule for next time:** Keep conifer decimation at `0.16–0.22` (lush silhouette, ~20s CPU render) and always run `python3 -m py_compile` + check `__main__` presence before launching a render or pushing to CI.

### Rule 36: Reference softness is not the look; never add blur, grain or compression to match a low-quality reference grab
- **Mistake:** v3 planned "slight blur, grain and video-compression softness" because the old reference frame looked soft.
- **Why it happened:** The old reference was a low-quality 608x1080 grab, not the creators' real output.
- **Rule for next time:** Keep renders crisp. Get the best source first: download the 1440x2560 stream (yt-dlp on the owner's laptop works; the box is blocked) and pick the sharpest still frame of the same shot.

### Rule 37: CopyFromBox cannot write outside the user's home folder on the laptop
- **Mistake:** Copying to `C:\ShortsEngine\` was refused.
- **Why it happened:** File copy tools are limited to the home folder on that computer.
- **Rule for next time:** Copy to `ShortsEngine/...` (lands in `C:\Users\shahi\ShortsEngine\`) and set `RENDER_ROOT` to that folder.

### Rule 38: Procedural weave at scale ~1000/m is sub-pixel and invisible; check thread size in pixels
- **Mistake:** v4 iter1 weave (scale 1100 per metre) did not show on the coat.
- **Why it happened:** At ~230 px per metre on the character, threads were ~0.25 px.
- **Rule for next time:** Size weave so one thread is 1.5–3 px on the output (about 80–150 per metre at 540x960), and verify with a zoomed coat crop before scoring.

### Rule 39: A pinned cloth sim makes a hanging tail; a draped scarf across the chest must be authored
- **Mistake:** The simulated scarf hung straight down in v3 and v4 iter1–2, while the reference scarf lies diagonally across the chest.
- **Why it happened:** Gravity dominates a free-hanging pinned strip.
- **Rule for next time:** For a still frame where the scarf is draped/tucked, model the drape as a shaped band on the chest; keep simulation for moving, wind-blown scarves.

### Rule 40: Compare rounds on the same reference, and re-score the previous best on the new reference
- **Mistake:** Swapping to the HQ reference changes SSIM and dE, so raw numbers from v3 were not directly comparable.
- **Rule for next time:** When the reference changes, re-score the previous best against it (done: v3 iter6 = SSIM 0.240, pal dE 8.89, sky dE 16.47 on the HQ ref) and report both.
