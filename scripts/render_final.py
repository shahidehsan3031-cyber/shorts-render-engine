"""Master 5-Act Animated Renderer for RmxkjitYDWY Clone (Headless Blender 4.3+ Cycles CPU).

Usage:
  blender -b --python-exit-code 1 -P render_final.py -- [--full-hd] [--samples 12] [--frames-per-act 24]
Defaults to fast box preview (540x960, 12spp, 24 frames/act -> upscaled to 1080x1920 in assemble_final.py).
On GitHub Actions, pass --full-hd --samples 32 --frames-per-act 48 for native 1080x1920 production renders!
"""
import argparse
import math
import os
import sys
import time
import bpy
from mathutils import Vector

sys.path.insert(0, "/workspace/engine-research/clone/scripts")
from npc_builder import (
    create_base_npc, apply_npc_layers, set_bone_rot,
    animate_breathing_idle, animate_laughing_captain, make_pbr_mat, _parent_to_bone, _link
)
from props_and_sets import (
    setup_world_hdri, create_bazooka_tube, create_piper_l4,
    create_fighter_plane, build_hangar_env, build_airstrip_env, build_diagram_env, create_pine_tree
)

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
parser = argparse.ArgumentParser()
parser.add_argument("--full-hd", action="store_true")
parser.add_argument("--samples", type=int, default=12)
parser.add_argument("--frames-per-act", type=int, default=24)
parser.add_argument("--out-dir", default="/workspace/engine-research/clone/renders/final_frames")
args = parser.parse_args(argv)

RES_X, RES_Y = (1080, 1920) if args.full_hd else (540, 960)
SPP = args.samples
N_FRAMES = args.frames_per_act
OUT_DIR = args.out_dir
os.makedirs(OUT_DIR, exist_ok=True)

HDRI_HANGAR = "/workspace/engine-research/clone/assets/hdri/hangar_interior.hdr"
HDRI_AIRFIELD = "/workspace/engine-research/clone/assets/hdri/overcast_airfield.hdr"


def reset_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = SPP
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = 0.04
    scene.cycles.use_denoising = True
    scene.cycles.denoiser = "OPENIMAGEDENOISE"
    scene.cycles.max_bounces = 3
    scene.cycles.diffuse_bounces = 2
    scene.cycles.glossy_bounces = 1
    scene.cycles.transparent_max_bounces = 5
    scene.render.resolution_x = RES_X
    scene.render.resolution_y = RES_Y
    scene.render.image_settings.file_format = "PNG"
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Medium High Contrast"
    scene.render.fps = 24
    return scene


def add_camera(name, location, target, lens_mm=28.0, fstop=3.2):
    cam_data = bpy.data.cameras.new(name)
    cam_data.lens = lens_mm
    cam_data.sensor_width = 36.0
    cam_data.dof.use_dof = True
    cam_data.dof.focus_distance = (Vector(target) - Vector(location)).length
    cam_data.dof.aperture_fstop = fstop
    cam_obj = bpy.data.objects.new(name, cam_data)
    bpy.context.scene.collection.objects.link(cam_obj)
    cam_obj.location = location
    cam_obj.rotation_euler = (Vector(target) - Vector(location)).to_track_quat("-Z", "Y").to_euler()
    bpy.context.scene.camera = cam_obj
    return cam_obj


def add_wind(strength=3.0, location=(-1.5, -1.0, 1.2), rot=(0, math.pi / 2, 0)):
    bpy.ops.object.effector_add(type="WIND", location=location, rotation=rot)
    w = bpy.context.active_object
    w.field.strength = strength
    w.field.noise = 1.4
    w.field.flow = 0.5
    return w


def bake_and_render_act(act_idx, act_name, total_frames):
    scene = bpy.context.scene
    # Pre-roll 8 frames so cloth settles naturally under gravity/wind before frame 9
    preroll = 8
    scene.frame_start = 1
    scene.frame_end = preroll + total_frames
    for obj in bpy.data.objects:
        for m in obj.modifiers:
            if m.type == "CLOTH":
                m.point_cache.frame_start = 1
                m.point_cache.frame_end = preroll + total_frames
    bpy.ops.ptcache.bake_all(bake=True)

    act_dir = os.path.join(OUT_DIR, f"act{act_idx}_{act_name}")
    os.makedirs(act_dir, exist_ok=True)
    t0 = time.time()
    for i in range(total_frames):
        f = preroll + 1 + i
        scene.frame_set(f)
        scene.render.filepath = os.path.join(act_dir, f"frame_{i+1:04d}.png")
        bpy.ops.render.render(write_still=True)
    dt = time.time() - t0
    print(f"[ACT {act_idx} {act_name}] {total_frames} frames in {dt:.1f}s ({dt/total_frames:.2f}s/frame)")


# ===========================================================================
# ACT 1: Hangar — Charlie strapping 6 bazookas (camera subtle push-in + cloth sway)
# ===========================================================================
scene = reset_scene()
setup_world_hdri(HDRI_HANGAR, strength=0.45)
build_hangar_env(scene.collection)
charlie = create_base_npc("Charlie", location=(-0.25, 0.05, 0.0), rotation_z=math.radians(16))
apply_npc_layers(charlie, "charlie", expression_override="determined")
arm = charlie["armature"]
animate_breathing_idle(arm, 1, 8 + N_FRAMES, step=6, amp=1.2)
for f in range(1, 9 + N_FRAMES, 4):
    t = (f - 1) / max(1, N_FRAMES)
    set_bone_rot(arm, "upper_arm.L", (-42 - math.sin(t * 6.28) * 14, 0, 20), f)
    set_bone_rot(arm, "forearm.L", (-48 + math.sin(t * 6.28) * 12, 0, -15), f)
    set_bone_rot(arm, "head", (-4, 0, -10 + math.sin(t * 3.14) * 10), f)
for idx, (bx, by, bz) in enumerate([(0.68, -0.78, 0.92), (0.85, -0.65, 1.28), (1.02, -0.52, 1.64)]):
    create_bazooka_tube(f"FG_Bazooka_{idx}", location=(bx, by, bz), rotation=(0, math.radians(-16), math.radians(-38)), col=scene.collection)
add_wind(strength=2.5)
cam = add_camera("Cam_Act1", location=(-0.42, -2.35, 1.52), target=(0.10, -0.05, 1.15), lens_mm=28.0)
cam.keyframe_insert(data_path="location", frame=9)
cam.location = (-0.34, -2.10, 1.48)
cam.keyframe_insert(data_path="location", frame=8 + N_FRAMES)
bake_and_render_act(1, "hangar", N_FRAMES)

# ===========================================================================
# ACT 2: Muddy Airstrip — Laughing Captain (same base rig, swapped navy layers!)
# ===========================================================================
scene = reset_scene()
setup_world_hdri(HDRI_AIRFIELD, strength=0.85)
build_airstrip_env(scene.collection)
fighter = create_fighter_plane("Mustang", location=(1.8, 3.0, 0.0), rotation=(0, 0, math.radians(-146)), col=scene.collection)
captain = create_base_npc("Captain", location=(-0.22, -0.45, 0.0), rotation_z=math.radians(8))
apply_npc_layers(captain, "captain", expression_override="laughing")
animate_laughing_captain(captain["armature"], 1, 8 + N_FRAMES)
add_wind(strength=6.0)
cam = add_camera("Cam_Act2", location=(-0.30, -3.05, 1.14), target=(0.20, 0.35, 1.08), lens_mm=34.0)
cam.keyframe_insert(data_path="location", frame=9)
cam.location = (-0.24, -2.65, 1.16)
cam.keyframe_insert(data_path="location", frame=8 + N_FRAMES)
bake_and_render_act(2, "captain", N_FRAMES)

# ===========================================================================
# ACT 3: Treetop Flight — Piper L-4 "PAPER KITE" banking through misty pines
# ===========================================================================
scene = reset_scene()
setup_world_hdri(HDRI_AIRFIELD, strength=0.95, fog_density=0.006)
for i, (px, py) in enumerate([(-3.5, 5.0), (-0.5, 6.2), (2.5, 5.5), (5.5, 6.5), (-4.5, 9.0), (4.0, 9.5)]):
    create_pine_tree(f"ForestTop_{i}", (px, py, -3.0), 6.5, scene.collection)
plane = create_piper_l4("PaperKite", location=(0, 0, 4.0), rotation=(math.radians(10), math.radians(-6), math.radians(-18)), col=scene.collection, with_bazookas=True, flying=True)
pilot = create_base_npc("CharliePilot", location=(0.22, 0.02, 4.65), rotation_z=math.radians(-18))
apply_npc_layers(pilot, "charlie", expression_override="smirk")
pilot["armature"].scale = (0.72, 0.72, 0.72)
pilot["armature"].parent = plane["root"]
pilot["armature"].matrix_parent_inverse = plane["root"].matrix_world.inverted()
set_bone_rot(pilot["armature"], "upper_arm.L", (-55, 0, -25), 1)
set_bone_rot(pilot["armature"], "thigh.L", (-85, 0, 0), 1)
set_bone_rot(pilot["armature"], "thigh.R", (-85, 0, 0), 1)
set_bone_rot(pilot["armature"], "shin.L", (80, 0, 0), 1)
set_bone_rot(pilot["armature"], "shin.R", (80, 0, 0), 1)
# Dynamic aircraft banking + forward glide!
plane["root"].keyframe_insert(data_path="location", frame=9)
plane["root"].keyframe_insert(data_path="rotation_euler", frame=9)
plane["root"].location = (0.65, 0.15, 4.25)
plane["root"].rotation_euler = (math.radians(18), math.radians(-12), math.radians(-14))
plane["root"].keyframe_insert(data_path="location", frame=8 + N_FRAMES)
plane["root"].keyframe_insert(data_path="rotation_euler", frame=8 + N_FRAMES)
add_wind(strength=15.0)
cam = add_camera("Cam_Act3", location=(1.40, -4.15, 5.35), target=(0.35, 0.0, 5.25), lens_mm=32.0)
cam.keyframe_insert(data_path="location", frame=9)
cam.location = (1.95, -3.95, 5.65)
cam.keyframe_insert(data_path="location", frame=8 + N_FRAMES)
bake_and_render_act(3, "flight", N_FRAMES)

# ===========================================================================
# ACT 4: Foggy French Road — Rocket Strike & Panzer Tank Explosion Physics!
# ===========================================================================
scene = reset_scene()
setup_world_hdri(HDRI_AIRFIELD, strength=0.72, fog_density=0.008)
build_airstrip_env(scene.collection)
# Panzer tank on foggy road
mat_grey = make_pbr_mat("Mat_PanzerGrey", (0.14, 0.16, 0.15), roughness=0.55, metallic=0.45, bump_strength=0.14)
mat_track = make_pbr_mat("Mat_TankTrack", (0.05, 0.05, 0.05), roughness=0.85)
tank_root = bpy.data.objects.new("Panzer", None)
tank_root.location = (0.0, 1.8, 0.0)
tank_root.rotation_euler = (0, 0, math.radians(-22))
scene.collection.objects.link(tank_root)
bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0, 0, 0.85))
hull = bpy.context.active_object; hull.scale = (4.2, 2.3, 0.95); bpy.ops.object.transform_apply(scale=True)
hull.data.materials.append(mat_grey); hull.parent = tank_root
bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.15, 0, 1.65))
tur = bpy.context.active_object; tur.scale = (1.9, 1.6, 0.78); bpy.ops.object.transform_apply(scale=True)
tur.data.materials.append(mat_grey); tur.parent = tank_root
bpy.ops.mesh.primitive_cylinder_add(vertices=14, radius=0.09, depth=2.8, location=(2.2, 0, 1.68), rotation=(0, math.pi / 2, 0))
bar = bpy.context.active_object; bar.data.materials.append(mat_grey); bar.parent = tank_root
for s in (-1.0, 1.0):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0, s * 1.25, 0.45))
    tr = bpy.context.active_object; tr.scale = (4.5, 0.42, 0.86); bpy.ops.object.transform_apply(scale=True)
    tr.data.materials.append(mat_track); tr.parent = tank_root

# Enemy Tanker NPC beside tank (3rd character from SAME base rig!)
tanker = create_base_npc("Tanker", location=(-1.45, -0.35, 0.0), rotation_z=math.radians(28))
apply_npc_layers(tanker, "tanker", expression_override="stern")
animate_breathing_idle(tanker["armature"], 1, 8 + N_FRAMES, step=6, amp=1.5)

# Incoming Bazooka Rocket + Glowing Fireball Explosion on impact!
mat_fire = bpy.data.materials.new("Mat_Fireball")
mat_fire.use_nodes = True
fnt = mat_fire.node_tree; fnt.nodes.clear()
fout = fnt.nodes.new("ShaderNodeOutputMaterial")
fem = fnt.nodes.new("ShaderNodeEmission")
fem.inputs["Color"].default_value = (1.0, 0.32, 0.04, 1.0)
fem.inputs["Strength"].default_value = 18.0
fnt.links.new(fem.outputs["Emission"], fout.inputs["Surface"])

bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=0.06, depth=0.65, location=(2.4, 0.8, 5.2), rotation=(0, math.radians(-52), math.radians(-20)))
rocket = bpy.context.active_object
rocket.data.materials.append(mat_fire)
rocket.keyframe_insert(data_path="location", frame=9)
rocket.location = (0.15, 1.8, 2.05)
impact_f = 9 + N_FRAMES // 2
rocket.keyframe_insert(data_path="location", frame=impact_f)
rocket.scale = (0.01, 0.01, 0.01)
rocket.keyframe_insert(data_path="scale", frame=impact_f + 1)

# Expanding Fireball + Orange Point Light flash on impact!
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=0.1, location=(0.15, 1.8, 2.15))
boom = bpy.context.active_object
boom.data.materials.append(mat_fire)
boom.scale = (0.01, 0.01, 0.01)
boom.keyframe_insert(data_path="scale", frame=impact_f - 1)
boom.scale = (14.5, 14.5, 16.0)
boom.keyframe_insert(data_path="scale", frame=impact_f + 4)
boom.scale = (20.0, 20.0, 24.0)
boom.keyframe_insert(data_path="scale", frame=8 + N_FRAMES)

bl_data = bpy.data.lights.new("BoomLight", type="POINT")
bl_data.color = (1.0, 0.42, 0.08)
bl_data.energy = 0.0
bl_obj = bpy.data.objects.new("BoomLight", bl_data)
bl_obj.location = (0.15, 1.2, 2.6)
scene.collection.objects.link(bl_obj)
bl_data.keyframe_insert(data_path="energy", frame=impact_f - 1)
bl_data.energy = 6000.0
bl_data.keyframe_insert(data_path="energy", frame=impact_f + 2)
bl_data.energy = 1500.0
bl_data.keyframe_insert(data_path="energy", frame=8 + N_FRAMES)

add_wind(strength=4.0)
cam = add_camera("Cam_Act4", location=(-0.5, -4.6, 1.75), target=(0.0, 1.6, 1.65), lens_mm=30.0)
# Handheld camera impact shake!
cam.keyframe_insert(data_path="location", frame=impact_f - 1)
cam.location = (-0.38, -4.55, 1.92)
cam.keyframe_insert(data_path="location", frame=impact_f + 1)
cam.location = (-0.62, -4.62, 1.65)
cam.keyframe_insert(data_path="location", frame=impact_f + 3)
cam.location = (-0.48, -4.58, 1.76)
cam.keyframe_insert(data_path="location", frame=impact_f + 6)
bake_and_render_act(4, "explosion", N_FRAMES)

# ===========================================================================
# ACT 5: Tactical Tank Armor Diagram — Charlie tapping red TOP armor
# ===========================================================================
scene = reset_scene()
setup_world_hdri(None, strength=0.55, bg_color=(0.86, 0.84, 0.76, 1.0))
build_diagram_env(scene.collection)
charlie_d = create_base_npc("CharlieDiag", location=(-0.62, 0.40, 0.0), rotation_z=math.radians(-18))
apply_npc_layers(charlie_d, "charlie", expression_override="pointing")
arm_d = charlie_d["armature"]
set_bone_rot(arm_d, "upper_arm.L", (-38, 0, -68), 1)
set_bone_rot(arm_d, "forearm.L", (-18, 0, -10), 1)
bpy.context.view_layer.update()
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
# Animate Charlie tapping the pointer stick on the thin red TOP armor!
for f in range(9, 9 + N_FRAMES, 4):
    tap = math.sin((f - 9) * 0.85) * 6.0
    set_bone_rot(arm_d, "upper_arm.L", (-38 + tap, 0, -68), f)
    set_bone_rot(arm_d, "head", (tap * 0.4, 0, 4.0), f)
add_camera("Cam_Act5", location=(0.0, -3.55, 1.62), target=(0.0, 1.0, 1.72), lens_mm=44.0, fstop=8.0)
bake_and_render_act(5, "diagram", N_FRAMES)

print("=== ALL 5 ACTS RENDERED SUCCESSFULLY ===")
