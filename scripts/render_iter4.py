"""Iteration 3: Render 4 hero shots with v3 fixes (Object-projected -Y faces, AgX rich albedos, smooth cloth, 3/4 cockpit, bone-held pointer)."""
import math, os, sys, time, bpy
from mathutils import Vector

sys.path.insert(0, "/workspace/engine-research/clone/scripts")
from npc_builder import create_base_npc, apply_npc_layers, set_bone_rot, animate_laughing_captain, make_pbr_mat, _parent_to_bone, _link
from props_and_sets import (
    setup_world_hdri, create_bazooka_tube, create_piper_l4,
    create_fighter_plane, build_hangar_env, build_airstrip_env, build_diagram_env, create_pine_tree
)

OUT_DIR = "/workspace/engine-research/clone/renders/iter4"
os.makedirs(OUT_DIR, exist_ok=True)
HDRI_HANGAR = "/workspace/engine-research/clone/assets/hdri/hangar_interior.hdr"
HDRI_AIRFIELD = "/workspace/engine-research/clone/assets/hdri/overcast_airfield.hdr"


def reset_scene(res_x=540, res_y=960, samples=24):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = samples
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = 0.03
    scene.cycles.use_denoising = True
    scene.cycles.denoiser = "OPENIMAGEDENOISE"
    scene.cycles.max_bounces = 4
    scene.cycles.diffuse_bounces = 2
    scene.cycles.glossy_bounces = 2
    scene.cycles.transparent_max_bounces = 6
    scene.render.resolution_x = res_x
    scene.render.resolution_y = res_y
    scene.render.image_settings.file_format = "PNG"
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Medium High Contrast"
    scene.render.fps = 24
    return scene


def add_camera(name, location, target, lens_mm=28.0, fstop=2.8):
    cam_data = bpy.data.cameras.new(name)
    cam_data.lens = lens_mm
    cam_data.sensor_width = 36.0
    cam_data.dof.use_dof = True
    cam_data.dof.focus_distance = (Vector(target) - Vector(location)).length
    cam_data.dof.aperture_fstop = fstop
    cam_obj = bpy.data.objects.new(name, cam_data)
    bpy.context.scene.collection.objects.link(cam_obj)
    cam_obj.location = location
    direction = Vector(target) - Vector(location)
    cam_obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    bpy.context.scene.camera = cam_obj
    return cam_obj


def add_wind(strength=3.0, location=(-1.5, -1.0, 1.2), rot=(0, math.pi / 2, 0)):
    bpy.ops.object.effector_add(type="WIND", location=location, rotation=rot)
    w = bpy.context.active_object
    w.field.strength = strength
    w.field.noise = 1.2
    w.field.flow = 0.5
    return w


def bake_cloth(end_frame=18):
    scene = bpy.context.scene
    scene.frame_start = 1
    scene.frame_end = end_frame
    for obj in bpy.data.objects:
        for m in obj.modifiers:
            if m.type == "CLOTH":
                m.point_cache.frame_start = 1
                m.point_cache.frame_end = end_frame
    bpy.ops.ptcache.bake_all(bake=True)
    scene.frame_set(end_frame)


def render_shot(shot_name, out_path):
    t0 = time.time()
    bpy.context.scene.render.filepath = out_path
    bpy.ops.render.render(write_still=True)
    dt = time.time() - t0
    print(f"[BENCH] {shot_name}: {dt:.2f}s")
    return dt


# ---- SHOT 1: Hangar Bazooka Strapping (Rule 14: foreground bazookas clear of torso!) ----
scene = reset_scene(540, 960, samples=24)
setup_world_hdri(HDRI_HANGAR, strength=0.45)
build_hangar_env(scene.collection)
charlie = create_base_npc("Charlie", location=(-0.25, 0.05, 0.0), rotation_z=math.radians(16))
apply_npc_layers(charlie, "charlie", expression_override="determined")
arm = charlie["armature"]
set_bone_rot(arm, "upper_arm.L", (-42, 0, 22), 1)
set_bone_rot(arm, "forearm.L", (-48, 0, -15), 1)
set_bone_rot(arm, "upper_arm.R", (-18, 0, -12), 1)
set_bone_rot(arm, "head", (-4, 0, -12), 1)
# 3 Foreground wing-strut bazookas positioned cleanly in front-right (y <= -0.62, x >= 0.55)
for idx, (bx, by, bz) in enumerate([(0.68, -0.78, 0.92), (0.85, -0.65, 1.28), (1.02, -0.52, 1.64)]):
    create_bazooka_tube(f"FG_Bazooka_{idx}", location=(bx, by, bz), rotation=(0, math.radians(-16), math.radians(-38)), col=scene.collection)
add_wind(strength=2.2)
bake_cloth(16)
add_camera("Cam_Shot1", location=(-0.38, -2.25, 1.50), target=(0.10, -0.05, 1.15), lens_mm=28.0, fstop=3.2)
t1 = render_shot("Shot1_Hangar", f"{OUT_DIR}/shot1_hangar.png")

# ---- SHOT 2: Muddy Airstrip + Laughing Captain ----
scene = reset_scene(540, 960, samples=24)
setup_world_hdri(HDRI_AIRFIELD, strength=0.85)
build_airstrip_env(scene.collection)
create_fighter_plane("Mustang", location=(1.8, 3.0, 0.0), rotation=(0, 0, math.radians(-146)), col=scene.collection)
captain = create_base_npc("Captain", location=(-0.22, -0.45, 0.0), rotation_z=math.radians(8))
apply_npc_layers(captain, "captain", expression_override="laughing")
animate_laughing_captain(captain["armature"], 1, 20)
add_wind(strength=5.0)
bake_cloth(18)
add_camera("Cam_Shot2", location=(-0.28, -2.95, 1.12), target=(0.20, 0.35, 1.08), lens_mm=34.0, fstop=3.5)
t2 = render_shot("Shot2_Captain", f"{OUT_DIR}/shot2_captain.png")

# ---- SHOT 3: Piper L-4 3/4 Cockpit Flight (Rule 12: 3/4 side-cockpit framing!) ----
scene = reset_scene(540, 960, samples=24)
setup_world_hdri(HDRI_AIRFIELD, strength=0.95, fog_density=0.006)
for i, (px, py) in enumerate([(-2.5, 5.0), (0.5, 6.5), (3.0, 5.5), (-4.0, 9.0), (4.0, 9.5)]):
    create_pine_tree(f"ForestTop_{i}", (px, py, -3.0), 6.5, scene.collection)
plane = create_piper_l4("PaperKite", location=(0, 0, 4.0), rotation=(math.radians(12), math.radians(-8), math.radians(-18)), col=scene.collection, with_bazookas=True, flying=True)
pilot = create_base_npc("CharliePilot", location=(0.22, 0.02, 4.65), rotation_z=math.radians(-18))
apply_npc_layers(pilot, "charlie", expression_override="smirk")
pilot["armature"].scale = (0.72, 0.72, 0.72)
set_bone_rot(pilot["armature"], "upper_arm.L", (-55, 0, -25), 1)
set_bone_rot(pilot["armature"], "thigh.L", (-85, 0, 0), 1)
set_bone_rot(pilot["armature"], "thigh.R", (-85, 0, 0), 1)
set_bone_rot(pilot["armature"], "shin.L", (80, 0, 0), 1)
set_bone_rot(pilot["armature"], "shin.R", (80, 0, 0), 1)
add_wind(strength=12.0)
bake_cloth(16)
# 3/4 front-side cockpit camera showing "PAPER KITE", Charlie in cockpit, and right-wing bazookas!
add_camera("Cam_Shot3", location=(1.45, -4.15, 5.40), target=(0.35, 0.0, 5.25), lens_mm=32.0, fstop=4.0)
t3 = render_shot("Shot3_Flight", f"{OUT_DIR}/shot3_flight.png")

# ---- SHOT 4: Tactical Tank Armor Diagram (Rule 13: bone-parented pointer stick + clear arm pose!) ----
scene = reset_scene(540, 960, samples=24)
setup_world_hdri(None, strength=0.55, bg_color=(0.86, 0.84, 0.76, 1.0))
build_diagram_env(scene.collection)
charlie_d = create_base_npc("CharlieDiag", location=(-0.62, 0.40, 0.0), rotation_z=math.radians(-18))
apply_npc_layers(charlie_d, "charlie", expression_override="pointing")
arm_d = charlie_d["armature"]
# Raise left arm cleanly to the side (+X) pointing up toward the red TOP armor!
set_bone_rot(arm_d, "upper_arm.L", (-38, 0, -68), 1)
set_bone_rot(arm_d, "forearm.L", (-18, 0, -10), 1)
bpy.context.view_layer.update()
# Create pointer stick starting at Charlie's left hand and angled up-right toward red TOP armor
hand_pos = arm_d.matrix_world @ arm_d.pose.bones["hand.L"].tail
target_top = Vector((0.35, 1.05, 2.58))
vec = target_top - hand_pos
mid = hand_pos + vec * 0.5
bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=0.011, depth=vec.length, location=mid)
stick = bpy.context.active_object
stick.rotation_euler = vec.to_track_quat("Z", "Y").to_euler()
stick.data.materials.append(make_pbr_mat("Mat_PointerStick", (0.58, 0.42, 0.16), roughness=0.45))
_link(stick, scene.collection)
_parent_to_bone(stick, arm_d, "hand.L")
bake_cloth(12)
add_camera("Cam_Shot4", location=(0.0, -3.55, 1.62), target=(0.0, 1.0, 1.72), lens_mm=44.0, fstop=8.0)
t4 = render_shot("Shot4_Diagram", f"{OUT_DIR}/shot4_diagram.png")

print(f"=== ITER4 TOTAL: {t1+t2+t3+t4:.2f}s (avg {(t1+t2+t3+t4)/4:.2f}s/frame) ===")
