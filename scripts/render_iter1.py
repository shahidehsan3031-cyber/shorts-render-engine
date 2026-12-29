"""Iteration 1: Render 4 hero shots (540x960 Cycles CPU) + benchmark sec/frame."""
import math
import os
import sys
import time
import bpy
from mathutils import Vector

sys.path.insert(0, "/workspace/engine-research/clone/scripts")
from npc_builder import create_base_npc, apply_npc_layers, set_bone_rot, animate_breathing_idle, animate_laughing_captain
from props_and_sets import (
    setup_world_hdri, create_bazooka_tube, create_piper_l4,
    create_fighter_plane, build_hangar_env, build_airstrip_env, build_diagram_env
)

OUT_DIR = "/workspace/engine-research/clone/renders/iter1"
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
    scene.cycles.transmission_bounces = 2
    scene.cycles.transparent_max_bounces = 4
    scene.render.resolution_x = res_x
    scene.render.resolution_y = res_y
    scene.render.resolution_percentage = 100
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


def add_wind(strength=2.5, location=(-1.5, -1.0, 1.2), rot=(0, math.pi / 2, 0)):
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
    print(f"[BENCH] {shot_name}: {dt:.2f}s -> {out_path}")
    return dt


# ---- SHOT 1: Hangar Bazooka Strapping (matches ref frame_01) ----
scene = reset_scene(540, 960, samples=24)
setup_world_hdri(HDRI_HANGAR, strength=0.65)
build_hangar_env(scene.collection)
charlie = create_base_npc("Charlie", location=(-0.15, 0.0, 0.0), rotation_z=math.radians(18))
apply_npc_layers(charlie, "charlie")
arm = charlie["armature"]
# Pose Charlie reaching up to strap bazookas on wing strut
set_bone_rot(arm, "upper_arm.R", (-55, 0, -25), 1)
set_bone_rot(arm, "forearm.R", (-45, 0, 15), 1)
set_bone_rot(arm, "upper_arm.L", (-20, 0, 15), 1)
set_bone_rot(arm, "head", (-6, 0, -12), 1)
# Foreground wing strut + 3 bazookas right side of frame (just like ref frame_01!)
for idx, (bx, by, bz) in enumerate([(0.65, -0.45, 1.05), (0.85, -0.10, 1.38), (1.05, 0.30, 1.72)]):
    create_bazooka_tube(f"FG_Bazooka_{idx}", location=(bx, by, bz), rotation=(0, math.radians(-14), math.radians(-35)), col=scene.collection)
add_wind(strength=1.8)
bake_cloth(16)
add_camera("Cam_Shot1", location=(-0.35, -2.05, 1.55), target=(0.15, 0.0, 1.15), lens_mm=28.0, fstop=3.2)
t1 = render_shot("Shot1_Hangar", f"{OUT_DIR}/shot1_hangar.png")

# ---- SHOT 2: Muddy Airstrip + Laughing Captain (matches ref frame_02) ----
scene = reset_scene(540, 960, samples=24)
setup_world_hdri(HDRI_AIRFIELD, strength=1.15)
build_airstrip_env(scene.collection)
create_fighter_plane("Mustang", location=(1.4, 2.2, 0.0), rotation=(0, 0, math.radians(-142)), col=scene.collection)
captain = create_base_npc("Captain", location=(-0.25, -0.35, 0.0), rotation_z=math.radians(8))
apply_npc_layers(captain, "captain")
animate_laughing_captain(captain["armature"], 1, 20)
add_wind(strength=4.5)
bake_cloth(18)
add_camera("Cam_Shot2", location=(-0.35, -2.85, 1.15), target=(0.15, 0.35, 1.10), lens_mm=34.0, fstop=3.5)
t2 = render_shot("Shot2_Captain", f"{OUT_DIR}/shot2_captain.png")

# ---- SHOT 3: Piper L-4 Treetop Flight + Cockpit (matches ref frame_04) ----
scene = reset_scene(540, 960, samples=24)
setup_world_hdri(HDRI_AIRFIELD, strength=0.95, fog_density=0.015)
plane = create_piper_l4("PaperKite", location=(0, 0, 4.0), rotation=(math.radians(14), math.radians(-8), math.radians(-35)), col=scene.collection, with_bazookas=True)
pilot = create_base_npc("CharliePilot", location=(0.25, 0.0, 4.25), rotation_z=math.radians(-35))
apply_npc_layers(pilot, "charlie")
pilot["armature"].scale = (0.72, 0.72, 0.72)
set_bone_rot(pilot["armature"], "upper_arm.L", (-65, 0, 35), 1)
add_wind(strength=12.0)
bake_cloth(16)
add_camera("Cam_Shot3", location=(2.6, -2.8, 5.1), target=(0.2, 0.0, 5.0), lens_mm=30.0, fstop=4.0)
t3 = render_shot("Shot3_Flight", f"{OUT_DIR}/shot3_flight.png")

# ---- SHOT 4: Tactical Tank Armor Diagram (matches ref frame_06) ----
scene = reset_scene(540, 960, samples=24)
setup_world_hdri(None, strength=0.6, bg_color=(0.88, 0.87, 0.81, 1.0))
build_diagram_env(scene.collection)
charlie_d = create_base_npc("CharlieDiag", location=(-0.52, 0.45, 0.0), rotation_z=math.radians(-22))
apply_npc_layers(charlie_d, "charlie")
set_bone_rot(charlie_d["armature"], "upper_arm.L", (-115, 0, 28), 1)
set_bone_rot(charlie_d["armature"], "forearm.L", (-20, 0, 0), 1)
# Wooden pointer stick in left hand pointing up at red TOP armor
bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=0.012, depth=1.55,
                                    location=(0.12, 0.62, 1.78), rotation=(0, math.radians(-32), 0))
stick = bpy.context.active_object
stick.data.materials.append(bpy.data.materials["Mat_PropWood"] if "Mat_PropWood" in bpy.data.materials else bpy.data.materials.new("StickWood"))
bake_cloth(12)
add_camera("Cam_Shot4", location=(0.0, -3.4, 1.55), target=(0.0, 1.0, 1.65), lens_mm=45.0, fstop=8.0)
t4 = render_shot("Shot4_Diagram", f"{OUT_DIR}/shot4_diagram.png")

print(f"=== ITER1 TOTAL: {t1+t2+t3+t4:.2f}s (avg {(t1+t2+t3+t4)/4:.2f}s/frame at 540x960 24spp) ===")
