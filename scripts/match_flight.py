"""1:1 Frame Match — FLIGHT Iteration 2 (Dutch banking angle, nose down-right, chipped weathered cowling, deep moody teal mist, Charlie reaching forward)."""
import math, os, random, sys, time
import bpy
from mathutils import Vector, Euler

sys.path.insert(0, "/workspace/engine-research/clone/scripts")
from npc_builder import make_pbr_mat, add_ink_outline, create_base_npc, apply_npc_layers, set_bone_rot
from props_and_sets import create_piper_l4, create_pine_tree

OUT_PATH = sys.argv[-1] if sys.argv[-1].endswith(".png") else "/workspace/engine-research/clone/renders/frame_match/flight_iter2.png"


def make_chipped_cowling_mat():
    mat = bpy.data.materials.new("Mat_ChippedCowling")
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    bsdf.inputs["Roughness"].default_value = 0.42
    bsdf.inputs["Metallic"].default_value = 0.55
    tc = nt.nodes.new("ShaderNodeTexCoord")
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 4.2; noise.inputs["Detail"].default_value = 10.0; noise.inputs["Roughness"].default_value = 0.72
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.38; ramp.color_ramp.elements[0].color = (0.06, 0.11, 0.05, 1.0)   # dark olive
    e1 = ramp.color_ramp.elements.new(0.56); e1.color = (0.24, 0.13, 0.05, 1.0)                               # rust brown
    ramp.color_ramp.elements[2].position = 0.68; ramp.color_ramp.elements[2].color = (0.62, 0.66, 0.68, 1.0)  # bare chipped aluminum!
    bump = nt.nodes.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.25
    nt.links.new(tc.outputs["Object"], noise.inputs["Vector"])
    nt.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def build_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    col = scene.collection

    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = 40
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = 0.02
    scene.cycles.use_denoising = True
    scene.cycles.denoiser = "OPENIMAGEDENOISE"
    scene.cycles.max_bounces = 4
    scene.cycles.diffuse_bounces = 2
    scene.cycles.glossy_bounces = 2
    scene.cycles.transparent_max_bounces = 6
    scene.render.resolution_x = 540
    scene.render.resolution_y = 960
    scene.render.image_settings.file_format = "PNG"
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - High Contrast"

    # Moody teal-grey color balance in Compositor
    scene.use_nodes = True
    cnt = scene.node_tree; cnt.nodes.clear()
    rl = cnt.nodes.new("CompositorNodeRLayers")
    cb = cnt.nodes.new("CompositorNodeColorBalance")
    cb.correction_method = "LIFT_GAMMA_GAIN"
    cb.lift = (0.94, 1.00, 1.00); cb.gamma = (0.92, 1.02, 1.02); cb.gain = (0.90, 1.02, 1.03)
    comp = cnt.nodes.new("CompositorNodeComposite")
    cnt.links.new(rl.outputs["Image"], cb.inputs["Image"])
    cnt.links.new(cb.outputs["Image"], comp.inputs["Image"])

    # Deep moody teal overcast sky
    world = bpy.data.worlds.new("FlightWorld")
    scene.world = world; world.use_nodes = True
    wnt = world.node_tree; wnt.nodes.clear()
    wout = wnt.nodes.new("ShaderNodeOutputWorld")
    wbg = wnt.nodes.new("ShaderNodeBackground")
    wbg.inputs["Color"].default_value = (0.24, 0.36, 0.38, 1.0)
    wbg.inputs["Strength"].default_value = 1.25
    wnt.links.new(wbg.outputs["Background"], wout.inputs["Surface"])

    # Distant misty pine treetops peeking ONLY at bottom 15% of frame
    rng = random.Random(33)
    for i in range(22):
        create_pine_tree(f"Tree_{i}", (rng.uniform(-8.0, 8.0), rng.uniform(7.0, 16.0), -2.4), rng.uniform(3.5, 5.2), col)

    # Finite mist box enveloping lower forest
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0, 10.0, 1.2))
    mist = bpy.context.active_object; mist.scale = (34.0, 20.0, 7.5); bpy.ops.object.transform_apply(scale=True)
    mf = bpy.data.materials.new("Mat_TealMist"); mf.use_nodes = True
    mnt = mf.node_tree; mnt.nodes.clear()
    mout = mnt.nodes.new("ShaderNodeOutputMaterial")
    mvol = mnt.nodes.new("ShaderNodeVolumeScatter")
    mvol.inputs["Color"].default_value = (0.36, 0.50, 0.52, 1.0)
    mvol.inputs["Density"].default_value = 0.055
    mnt.links.new(mvol.outputs["Volume"], mout.inputs["Volume"])
    mist.data.materials.append(mf)

    # Piper L-4 "PAPER KITE" pitched nose DOWN-RIGHT (pitch=+14 deg, roll=-14 deg, yaw=-36 deg)
    plane = create_piper_l4("PaperKite", location=(0.0, 0.0, 4.0),
                            rotation=(math.radians(-12), math.radians(16), math.radians(-38)),
                            col=col, with_bazookas=True, flying=True)
    # Apply chipped aluminum/rust weathering shader to cowling nose!
    chip_mat = make_chipped_cowling_mat()
    for o in bpy.data.objects:
        if o.parent == plane["root"] and o.type == "MESH" and len(o.data.materials) > 0 and "Nose" in o.data.materials[0].name:
            o.data.materials[0] = chip_mat

    # Charlie seated inside cockpit reaching forward (+X) to grip cockpit radio/trigger strut!
    pilot = create_base_npc("CharliePilot", location=(0.15, 0.02, 4.58), rotation_z=math.radians(-38), collection=col)
    apply_npc_layers(pilot, "charlie", expression_override="smirk")
    arm = pilot["armature"]
    arm.scale = (0.72, 0.72, 0.72)
    arm.parent = plane["root"]
    arm.matrix_parent_inverse = plane["root"].matrix_world.inverted()
    set_bone_rot(arm, "upper_arm.L", (-85, 0, -45), 1)
    set_bone_rot(arm, "forearm.L", (-5, 0, 0), 1)
    set_bone_rot(arm, "thigh.L", (-88, 0, 0), 1)
    set_bone_rot(arm, "thigh.R", (-88, 0, 0), 1)
    set_bone_rot(arm, "shin.L", (85, 0, 0), 1)
    set_bone_rot(arm, "shin.R", (85, 0, 0), 1)

    sun_d = bpy.data.lights.new("MoodySun", type="SUN")
    sun_d.energy = 3.2; sun_d.angle = math.radians(16); sun_d.color = (0.78, 0.90, 0.92)
    sun = bpy.data.objects.new("MoodySun", sun_d); sun.rotation_euler = (math.radians(38), 0, math.radians(-50)); col.objects.link(sun)

    # Aggressive Dutch-angle 3/4 cockpit camera matching ref_flight.png!
    cam_d = bpy.data.cameras.new("Cam_Flight")
    cam_d.lens = 30.0; cam_d.sensor_width = 36.0
    cam_d.dof.use_dof = True; cam_d.dof.focus_distance = 3.6; cam_d.dof.aperture_fstop = 3.2
    cam = bpy.data.objects.new("Cam_Flight", cam_d); col.objects.link(cam)
    cam.location = (1.85, -3.40, 5.25)
    look_q = (Vector((0.20, 0.0, 5.05)) - cam.location).to_track_quat("-Z", "Y")
    # Apply +14 deg Dutch roll around camera view axis!
    roll_q = Euler((0, 0, math.radians(14)), "XYZ").to_quaternion()
    cam.rotation_euler = (look_q @ roll_q).to_euler()
    scene.camera = cam

    t0 = time.time()
    scene.render.filepath = OUT_PATH
    bpy.ops.render.render(write_still=True)
    print(f"[FLIGHT MATCH V2] Rendered in {time.time()-t0:.2f}s -> {OUT_PATH}")


build_scene()
