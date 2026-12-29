"""1:1 Frame Match — CAPTAIN (ref_captain.png, PulpSnip RmxkjitYDWY)."""
import math, os, random, sys, time
import bpy
from mathutils import Vector

sys.path.insert(0, "/workspace/engine-research/clone/scripts")
from npc_builder import make_pbr_mat, add_ink_outline

OUT_PATH = sys.argv[-1] if sys.argv[-1].endswith(".png") else "/workspace/engine-research/clone/renders/frame_match/captain_iter1.png"
HDRI_AIRFIELD = "/workspace/engine-research/clone/assets/hdri/overcast_airfield.hdr"


def add_seg(p0, p1, radius, mat, outline=0.007):
    v = p1 - p0
    bpy.ops.mesh.primitive_cylinder_add(vertices=18, radius=radius, depth=v.length, location=p0 + v * 0.5)
    o = bpy.context.active_object
    o.rotation_euler = v.to_track_quat("Z", "Y").to_euler()
    for p in o.data.polygons: p.use_smooth = True
    o.data.materials.append(mat)
    if outline > 0: add_ink_outline(o, outline)
    return o


def build_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    col = scene.collection

    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = 36
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = 0.025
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
    scene.view_settings.look = "AgX - Medium High Contrast"

    # Overcast cloudy airfield HDRI
    world = bpy.data.worlds.new("AirfieldWorld")
    scene.world = world; world.use_nodes = True
    wnt = world.node_tree; wnt.nodes.clear()
    wout = wnt.nodes.new("ShaderNodeOutputWorld")
    wbg = wnt.nodes.new("ShaderNodeBackground"); wbg.inputs["Strength"].default_value = 0.72
    wenv = wnt.nodes.new("ShaderNodeTexEnvironment")
    wenv.image = bpy.data.images.load(HDRI_AIRFIELD, check_existing=True)
    wnt.links.new(wenv.outputs["Color"], wbg.inputs["Color"])
    wnt.links.new(wbg.outputs["Background"], wout.inputs["Surface"])

    # ---- 1. WET MUDDY AIRSTRIP GROUND (rich bumpy mud + wet puddles!) ----
    mat_mud = make_pbr_mat("Mat_WetMud", (0.08, 0.058, 0.038), roughness=0.38, coat=0.55, bump_scale=6.5, bump_strength=0.45, color_var=0.35)
    bpy.ops.mesh.primitive_plane_add(size=80.0, location=(0, 5, 0))
    bpy.context.active_object.data.materials.append(mat_mud)

    # Distant overcast pine forest + canvas tent + oil barrels
    rng = random.Random(22)
    mat_pine = make_pbr_mat("Mat_AirfieldPine", (0.06, 0.11, 0.06), roughness=0.92, bump_strength=0.25, color_var=0.22)
    for t in range(38):
        tx = rng.uniform(-16, 16); ty = rng.uniform(10, 24); h = rng.uniform(4.0, 8.5)
        for tier, (zf, rf, hf) in enumerate([(0.25, 0.23, 0.30), (0.48, 0.18, 0.28), (0.70, 0.13, 0.25), (0.88, 0.07, 0.20)]):
            bpy.ops.mesh.primitive_cone_add(vertices=8, radius1=h * rf, radius2=0.01, depth=h * hf,
                                            location=(tx, ty, h * zf), rotation=(0, 0, tier * 0.8))
            bpy.context.active_object.data.materials.append(mat_pine)

    # Olive canvas tent behind left wing + 3 oil drums right background (matching ref!)
    mat_tent = make_pbr_mat("Mat_Tent", (0.14, 0.18, 0.15), roughness=0.88)
    bpy.ops.mesh.primitive_cone_add(vertices=4, radius1=2.2, radius2=0.2, depth=1.6, location=(-2.4, 7.5, 0.8), rotation=(0, 0, math.radians(45)))
    bpy.context.active_object.data.materials.append(mat_tent)
    mat_drum = make_pbr_mat("Mat_Drum", (0.12, 0.14, 0.15), roughness=0.55, metallic=0.6)
    for dx in (2.3, 2.75, 3.2):
        bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=0.19, depth=0.62, location=(dx, 6.2, 0.31))
        bpy.context.active_object.data.materials.append(mat_drum)

    # ---- 2. DETAILED WWII BLUE P-51 FIGHTER PLANE (angled nose right-front!) ----
    p_root = bpy.data.objects.new("Fighter_Root", None)
    p_root.location = (0.15, 2.65, 0.0)
    p_root.rotation_euler = (0, 0, math.radians(-38))
    col.objects.link(p_root)
    bpy.context.view_layer.update()

    mat_blue = make_pbr_mat("Mat_MustangBlue", (0.04, 0.10, 0.30), roughness=0.24, metallic=0.78, coat=0.65, bump_scale=30, bump_strength=0.05, color_var=0.10)
    mat_alu = make_pbr_mat("Mat_Aluminum", (0.62, 0.66, 0.70), roughness=0.22, metallic=0.90, bump_strength=0.04, color_var=0.06)
    mat_blade = make_pbr_mat("Mat_PropBlade", (0.07, 0.08, 0.09), roughness=0.25, metallic=0.65, coat=0.4)
    mat_tire = make_pbr_mat("Mat_Tire", (0.03, 0.03, 0.035), roughness=0.85, bump_strength=0.18)

    # Tapered fuselage + cowling + chrome spinner nose
    bpy.ops.mesh.primitive_cone_add(vertices=28, radius1=0.62, radius2=0.48, depth=3.6, location=(0.4, 0, 1.48), rotation=(0, math.pi / 2, 0))
    f1 = bpy.context.active_object; f1.data.materials.append(mat_blue); add_ink_outline(f1, 0.012); f1.parent = p_root
    bpy.ops.mesh.primitive_cone_add(vertices=28, radius1=0.48, radius2=0.05, depth=0.75, location=(2.58, 0, 1.48), rotation=(0, math.pi / 2, 0))
    sp = bpy.context.active_object; sp.data.materials.append(mat_alu); add_ink_outline(sp, 0.010); sp.parent = p_root

    # Exhaust manifold stubs along engine cowling side
    for ex in (1.1, 1.32, 1.54, 1.76, 1.98):
        bpy.ops.mesh.primitive_cylinder_add(vertices=10, radius=0.045, depth=0.16, location=(ex, -0.56, 1.62), rotation=(math.pi / 2, 0, 0))
        es = bpy.context.active_object; es.data.materials.append(mat_blade); es.parent = p_root

    # 3 Huge Curved Dark-Grey Propeller Blades (exact iconic P-51 silhouette!)
    for a in (28, 148, 268):
        rad = math.radians(a)
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(2.25, 0.72 * math.sin(rad), 1.48 + 0.72 * math.cos(rad)))
        bl = bpy.context.active_object
        bl.scale = (0.04, 0.24, 1.42)
        bl.rotation_euler = (rad, math.radians(14), 0)
        bpy.ops.object.transform_apply(scale=True)
        bpy.ops.object.modifier_add(type="BEVEL"); bl.modifiers["Bevel"].width = 0.02
        bl.data.materials.append(mat_blade); add_ink_outline(bl, 0.008); bl.parent = p_root

    # Silver Aluminum Wing + 4 Wing Cannon Barrels + Hydraulic Landing Gear Struts & Wheels
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.45, 0, 1.05))
    wg = bpy.context.active_object; wg.scale = (1.55, 7.4, 0.14); bpy.ops.object.transform_apply(scale=True)
    wg.data.materials.append(mat_alu); add_ink_outline(wg, 0.012); wg.parent = p_root

    for wy in (2.0, 2.35, 2.7, -2.0, -2.35, -2.7):
        bpy.ops.mesh.primitive_cylinder_add(vertices=10, radius=0.025, depth=0.45, location=(1.35, wy, 1.04), rotation=(0, math.pi / 2, 0))
        gn = bpy.context.active_object; gn.data.materials.append(mat_blade); gn.parent = p_root

    for s in (-1.0, 1.0):
        bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=0.35, depth=0.22, location=(1.05, s * 1.55, 0.35), rotation=(math.pi / 2, 0, 0))
        wh = bpy.context.active_object; wh.data.materials.append(mat_tire); add_ink_outline(wh, 0.009); wh.parent = p_root
        bpy.ops.mesh.primitive_cylinder_add(vertices=14, radius=0.055, depth=0.78, location=(1.05, s * 1.55, 0.68))
        lg = bpy.context.active_object; lg.data.materials.append(mat_alu); lg.parent = p_root

    # ---- 3. HERO CHARACTER: LAUGHING CAPTAIN (1:1 Rounded-Square Head + Pompadour + Layered Scarf!) ----
    c_root = bpy.data.objects.new("Captain_Root", None)
    c_root.location = (-0.28, -0.40, 0.0)
    c_root.rotation_euler = (0, 0, math.radians(6))
    col.objects.link(c_root)
    bpy.context.view_layer.update()

    def wp(pt): return c_root.matrix_world @ Vector(pt)
    rz = c_root.rotation_euler.z

    mat_skin = make_pbr_mat("Mat_CapSkin", (0.94, 0.91, 0.87), roughness=0.62, bump_strength=0.01, color_var=0.01)
    mat_ink = make_pbr_mat("Mat_FaceInk", (0.012, 0.012, 0.016), roughness=0.95, bump_strength=0.0, color_var=0.0)
    mat_tongue = make_pbr_mat("Mat_Tongue", (0.68, 0.14, 0.18), roughness=0.6)
    mat_hair = make_pbr_mat("Mat_Pompadour", (0.02, 0.02, 0.025), roughness=0.52, coat=0.12)
    mat_navy = make_pbr_mat("Mat_NavyUniform", (0.035, 0.10, 0.28), roughness=0.68, bump_scale=28, bump_strength=0.12, sheen=0.45, color_var=0.14)
    mat_scarf = make_pbr_mat("Mat_IceScarf", (0.58, 0.72, 0.86), roughness=0.78, bump_scale=45, bump_strength=0.10, sheen=0.75)
    mat_belt = make_pbr_mat("Mat_CapBelt", (0.04, 0.04, 0.05), roughness=0.42)
    mat_silver = make_pbr_mat("Mat_SilverBtn", (0.80, 0.82, 0.85), roughness=0.22, metallic=0.92)
    mat_glove = make_pbr_mat("Mat_WhiteGlove", (0.92, 0.92, 0.94), roughness=0.55)
    mat_limb = make_pbr_mat("Mat_StickLeg", (0.02, 0.02, 0.025), roughness=0.45)

    # Rounded-square chibi head (just like ref_captain.png!)
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=wp((0, 0, 1.38)))
    head = bpy.context.active_object; head.scale = (0.48, 0.44, 0.46); head.rotation_euler = (0, 0, rz)
    bpy.ops.object.transform_apply(scale=True)
    bpy.ops.object.modifier_add(type="BEVEL"); head.modifiers["Bevel"].width = 0.11; head.modifiers["Bevel"].segments = 5
    for p in head.data.polygons: p.use_smooth = True
    head.data.materials.append(mat_skin); add_ink_outline(head, 0.014)

    # Swept Black Pompadour Hair Cap + Sideburns
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=wp((0, 0.02, 1.59)))
    hair = bpy.context.active_object; hair.scale = (0.52, 0.48, 0.18); hair.rotation_euler = (0, math.radians(-4), rz)
    bpy.ops.object.transform_apply(scale=True)
    bpy.ops.object.modifier_add(type="BEVEL"); hair.modifiers["Bevel"].width = 0.07; hair.modifiers["Bevel"].segments = 4
    for p in hair.data.polygons: p.use_smooth = True
    hair.data.materials.append(mat_hair); add_ink_outline(hair, 0.012)

    # Laughing Face cleanly on front plane (y = -0.224)
    def fbar(x, z, l, th, tilt, mat=mat_ink, y=-0.224):
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=wp((x, y, z)))
        o = bpy.context.active_object; o.scale = (l, 0.016, th); o.rotation_euler = (0, math.radians(tilt), rz)
        bpy.ops.object.transform_apply(scale=True); o.data.materials.append(mat)
    # Happy curved closed eyes (2 angled strokes each) + raised brows
    for sx in (-0.085, 0.085):
        fbar(sx - 0.018, 1.40, 0.044, 0.014, -28)
        fbar(sx + 0.018, 1.40, 0.044, 0.014,  28)
        fbar(sx, 1.46, 0.072, 0.015, 8 if sx < 0 else -8)
    # Wide open laughing D-mouth + white top teeth + pink tongue!
    bpy.ops.mesh.primitive_uv_sphere_add(segments=18, ring_count=12, radius=1.0, location=wp((0, -0.220, 1.30)))
    m = bpy.context.active_object; m.scale = (0.090, 0.018, 0.052); m.rotation_euler = (0, 0, rz)
    bpy.ops.object.transform_apply(scale=True); m.data.materials.append(mat_ink)
    fbar(0, 1.335, 0.155, 0.016, 0, mat_glove, -0.228)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=10, radius=1.0, location=wp((0, -0.228, 1.275)))
    tg = bpy.context.active_object; tg.scale = (0.058, 0.014, 0.022); tg.rotation_euler = (0, 0, rz)
    bpy.ops.object.transform_apply(scale=True); tg.data.materials.append(mat_tongue)

    # Double-breasted Royal Navy Tunic + Silver Buttons + Belt + Shorts
    bpy.ops.mesh.primitive_cylinder_add(vertices=28, radius=0.165, depth=0.46, location=wp((0, 0, 0.87)))
    jkt = bpy.context.active_object; jkt.scale = (1.15, 0.78, 1.0); jkt.rotation_euler = (0, 0, rz)
    bpy.ops.object.transform_apply(scale=True)
    bpy.ops.object.modifier_add(type="BEVEL"); jkt.modifiers["Bevel"].width = 0.03
    for p in jkt.data.polygons: p.use_smooth = True
    jkt.data.materials.append(mat_navy); add_ink_outline(jkt, 0.011)

    for bx in (-0.055, 0.055):
        for bz in (0.76, 0.86, 0.96):
            bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=8, radius=0.014, location=wp((bx, -0.135, bz)))
            bpy.context.active_object.data.materials.append(mat_silver)

    bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=0.172, depth=0.052, location=wp((0, 0, 0.67)))
    blt = bpy.context.active_object; blt.scale = (1.15, 0.80, 1.0); blt.rotation_euler = (0, 0, rz)
    bpy.ops.object.transform_apply(scale=True); blt.data.materials.append(mat_belt); add_ink_outline(blt, 0.005)
    bpy.ops.mesh.primitive_cube_add(size=0.058, location=wp((0, -0.142, 0.67)))
    bkl = bpy.context.active_object; bkl.scale = (1.1, 0.3, 0.85); bkl.rotation_euler = (0, 0, rz); bkl.data.materials.append(mat_silver)

    # Flowing Ice-Blue Aviator Scarf (collar knot + sculpted wind-draped diagonal sash!)
    bpy.ops.mesh.primitive_torus_add(major_radius=0.145, minor_radius=0.045, location=wp((0, 0, 1.11)), rotation=(0, 0, rz))
    sc_col = bpy.context.active_object; sc_col.data.materials.append(mat_scarf); add_ink_outline(sc_col, 0.007)
    # Draped cloth tail curving diagonally across right chest
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=8, y_subdivisions=16, size=1.0, location=wp((0.06, -0.18, 0.94)))
    sc = bpy.context.active_object; sc.scale = (0.16, 0.34, 1.0); sc.rotation_euler = (math.radians(82), math.radians(-16), rz)
    bpy.ops.object.transform_apply(scale=True)
    for p in sc.data.polygons: p.use_smooth = True
    # Add natural wind wave displacement along scarf vertices
    for v in sc.data.vertices:
        v.co.y += math.sin(v.co.z * 14.0) * 0.018
        v.co.x += math.cos(v.co.z * 10.0) * 0.014
    sc.data.materials.append(mat_scarf)
    sol = sc.modifiers.new("Thick", "SOLIDIFY"); sol.thickness = 0.012
    add_ink_outline(sc, 0.006)

    # Seamless Connected Arms with White Gloves
    for s in (-1.0, 1.0):
        sh = wp((s * 0.185, 0, 1.01)); el = wp((s * 0.22, -0.02, 0.78)); ha = wp((s * 0.21, -0.06, 0.56))
        for pt, rad in [(sh, 0.058), (el, 0.048)]:
            bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=12, radius=rad, location=pt)
            o = bpy.context.active_object; o.data.materials.append(mat_navy); add_ink_outline(o, 0.006)
        add_seg(sh, el, 0.052, mat_navy); add_seg(el, ha, 0.045, mat_navy)
        bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=12, radius=0.058, location=ha)
        gl = bpy.context.active_object; gl.data.materials.append(mat_glove); add_ink_outline(gl, 0.006)

    # Navy shorts + thin stick legs + boots
    for sx in (-0.088, 0.088):
        bpy.ops.mesh.primitive_cylinder_add(vertices=18, radius=0.082, depth=0.22, location=wp((sx, 0, 0.54)))
        sh = bpy.context.active_object; sh.data.materials.append(mat_navy); add_ink_outline(sh, 0.008)
        bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=0.020, depth=0.46, location=wp((sx, 0, 0.26)))
        bpy.context.active_object.data.materials.append(mat_limb)

    # Soft overcast sun
    sun_d = bpy.data.lights.new("OvercastSun", type="SUN")
    sun_d.energy = 2.4; sun_d.angle = math.radians(22); sun_d.color = (0.90, 0.95, 1.0)
    sun = bpy.data.objects.new("OvercastSun", sun_d); sun.rotation_euler = (math.radians(45), 0, math.radians(-30)); col.objects.link(sun)

    # Camera matching ref_captain.png
    cam_d = bpy.data.cameras.new("Cam_Cap")
    cam_d.lens = 28.0; cam_d.sensor_width = 36.0
    cam_d.dof.use_dof = True; cam_d.dof.focus_distance = 2.65; cam_d.dof.aperture_fstop = 4.0
    cam = bpy.data.objects.new("Cam_Cap", cam_d); col.objects.link(cam)
    cam.location = (-0.30, -3.55, 1.12)
    cam.rotation_euler = (Vector((0.15, 0.40, 1.15)) - cam.location).to_track_quat("-Z", "Y").to_euler()
    scene.camera = cam

    t0 = time.time()
    scene.render.filepath = OUT_PATH
    bpy.ops.render.render(write_still=True)
    print(f"[CAPTAIN MATCH] Rendered in {time.time()-t0:.2f}s -> {OUT_PATH}")


build_scene()
