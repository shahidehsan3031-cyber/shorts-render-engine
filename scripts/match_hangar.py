"""1:1 Frame Match — HANGAR Iteration 3:
- Smooth curved helmet opening (subdivided + smooth rim) + center seam
- Seamless connected arms (exact joint-to-joint tubes + elbow spheres)
- Solid corrugated hangar roof fascia (no sky gaps) + jagged misty pine tree line
- Blender Compositor Fog Glow bloom on enamel lamp + vintage warm color grade
"""
import math, os, random, sys, time
import bpy, bmesh
from mathutils import Vector, Euler

sys.path.insert(0, "/workspace/engine-research/clone/scripts")
from npc_builder import make_pbr_mat, add_ink_outline

OUT_PATH = sys.argv[-1] if sys.argv[-1].endswith(".png") else "/workspace/engine-research/clone/renders/frame_match/hangar_iter3.png"


def make_wood_plank_mat(name="Mat_WoodFloorRich"):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    bsdf.inputs["Roughness"].default_value = 0.56
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (14.0, 1.4, 1.0)
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 5.0
    noise.inputs["Detail"].default_value = 10.0
    noise.inputs["Distortion"].default_value = 1.6
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.25
    ramp.color_ramp.elements[0].color = (0.11, 0.068, 0.028, 1.0)
    ramp.color_ramp.elements[1].position = 0.78
    ramp.color_ramp.elements[1].color = (0.34, 0.22, 0.095, 1.0)
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.26
    bump.inputs["Distance"].default_value = 0.008
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], noise.inputs["Vector"])
    nt.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def make_emissive_mat(name, color, strength=26.0):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (*color, 1.0)
    em.inputs["Strength"].default_value = strength
    nt.links.new(em.outputs["Emission"], out.inputs["Surface"])
    return mat


def add_limb_seg(p0, p1, radius, mat, outline=0.007):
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
    scene.cycles.samples = 44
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
    scene.view_settings.exposure = 0.05

    # Compositor: Fog Glow bloom on enamel lamp + warm vintage war-film grade!
    scene.use_nodes = True
    cnt = scene.node_tree; cnt.nodes.clear()
    rl = cnt.nodes.new("CompositorNodeRLayers")
    glare = cnt.nodes.new("CompositorNodeGlare")
    glare.glare_type = "FOG_GLOW"
    glare.quality = "HIGH"
    glare.threshold = 1.6
    glare.mix = -0.35
    glare.size = 7
    cb = cnt.nodes.new("CompositorNodeColorBalance")
    cb.correction_method = "LIFT_GAMMA_GAIN"
    cb.lift = (0.98, 0.96, 0.92)
    cb.gamma = (1.03, 1.00, 0.92)
    cb.gain = (1.06, 1.01, 0.90)
    comp = cnt.nodes.new("CompositorNodeComposite")
    cnt.links.new(rl.outputs["Image"], glare.inputs["Image"])
    cnt.links.new(glare.outputs["Image"], cb.inputs["Image"])
    cnt.links.new(cb.outputs["Image"], comp.inputs["Image"])

    # Warm hazy overcast sky outside hangar
    world = bpy.data.worlds.new("HangarWorld")
    scene.world = world
    world.use_nodes = True
    wnt = world.node_tree; wnt.nodes.clear()
    wout = wnt.nodes.new("ShaderNodeOutputWorld")
    wbg = wnt.nodes.new("ShaderNodeBackground")
    wbg.inputs["Color"].default_value = (0.64, 0.61, 0.50, 1.0)
    wbg.inputs["Strength"].default_value = 1.15
    wnt.links.new(wbg.outputs["Background"], wout.inputs["Surface"])

    # ---- 1. FLOORBOARDS + SCATTERED STRAW ----
    mat_plank = make_wood_plank_mat()
    mat_gap = make_pbr_mat("Mat_FloorUnder", (0.012, 0.008, 0.005), roughness=0.95, bump_strength=0.0)
    bpy.ops.mesh.primitive_plane_add(size=18.0, location=(0, 1.0, -0.055))
    bpy.context.active_object.data.materials.append(mat_gap)

    rng = random.Random(101)
    for i in range(-14, 15):
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(i * 0.28, 0.5, -0.025))
        p = bpy.context.active_object; p.scale = (0.264, 10.0, 0.05); bpy.ops.object.transform_apply(scale=True)
        p.data.materials.append(mat_plank)

    mat_straw = make_pbr_mat("Mat_Straw", (0.58, 0.45, 0.16), roughness=0.80, bump_strength=0.05)
    for s in range(130):
        bpy.ops.mesh.primitive_cylinder_add(vertices=5, radius=0.004, depth=rng.uniform(0.12, 0.28),
                                            location=(rng.uniform(-1.8, 1.8), rng.uniform(-1.6, 2.2), 0.005),
                                            rotation=(math.pi / 2, 0, rng.uniform(0, math.pi)))
        bpy.context.active_object.data.materials.append(mat_straw)

    # ---- 2. SOLID CORRUGATED HANGAR ROOF HEADER & ENAMEL PENDANT LAMP ----
    mat_corrug = make_pbr_mat("Mat_CorrugatedRoof", (0.12, 0.10, 0.072), roughness=0.72, metallic=0.30, bump_scale=40, bump_strength=0.14)
    mat_corrug_back = make_pbr_mat("Mat_CorrugBack", (0.06, 0.05, 0.038), roughness=0.82, metallic=0.25)
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.5, 2.95))
    roof = bpy.context.active_object; roof.scale = (12.0, 5.2, 0.18); bpy.ops.object.transform_apply(scale=True)
    roof.data.materials.append(mat_corrug_back)
    # Solid fascia panel behind ribs so NO sky leaks between ribs!
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 3.08, 2.86))
    fascia = bpy.context.active_object; fascia.scale = (12.0, 0.08, 0.72); bpy.ops.object.transform_apply(scale=True)
    fascia.data.materials.append(mat_corrug_back)
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 3.00, 2.52))
    beam = bpy.context.active_object; beam.scale = (12.0, 0.24, 0.14); bpy.ops.object.transform_apply(scale=True)
    beam.data.materials.append(mat_corrug)
    for r in range(-32, 33):
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(r * 0.12, 3.01, 2.86))
        rib = bpy.context.active_object; rib.scale = (0.055, 0.07, 0.65); bpy.ops.object.transform_apply(scale=True)
        rib.data.materials.append(mat_corrug)

    bpy.ops.mesh.primitive_cylinder_add(vertices=10, radius=0.010, depth=0.6, location=(0.45, 2.35, 2.65))
    bpy.context.active_object.data.materials.append(mat_corrug)
    bpy.ops.mesh.primitive_cone_add(vertices=28, radius1=0.28, radius2=0.06, depth=0.11, location=(0.45, 2.35, 2.35))
    shade = bpy.context.active_object
    shade.data.materials.append(make_pbr_mat("Mat_EnamelShade", (0.12, 0.14, 0.11), roughness=0.28, metallic=0.5))
    bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=12, radius=0.075, location=(0.45, 2.35, 2.29))
    bpy.context.active_object.data.materials.append(make_emissive_mat("Mat_LampBulb", (1.0, 0.96, 0.84), 30.0))

    # ---- 3. MISTY DISTANT PINE TREE LINE (jagged multi-tier evergreens far away in haze!) ----
    mat_field = make_pbr_mat("Mat_AirfieldGrass", (0.24, 0.25, 0.17), roughness=0.92, bump_strength=0.20, color_var=0.25)
    bpy.ops.mesh.primitive_plane_add(size=90.0, location=(0, 36.0, -0.06))
    bpy.context.active_object.data.materials.append(mat_field)

    mat_pine = make_pbr_mat("Mat_DistPineNeedles", (0.11, 0.16, 0.08), roughness=0.96, bump_scale=20, bump_strength=0.35, color_var=0.25)
    for t in range(55):
        tx = rng.uniform(-22, 22)
        ty = rng.uniform(18, 34)
        h = rng.uniform(3.2, 6.8)
        for tier, (zf, rf, hf) in enumerate([(0.25, 0.22, 0.30), (0.45, 0.18, 0.28), (0.65, 0.14, 0.26), (0.83, 0.09, 0.22), (0.95, 0.04, 0.14)]):
            bpy.ops.mesh.primitive_cone_add(vertices=7, radius1=h * rf, radius2=0.01, depth=h * hf,
                                            location=(tx, ty, h * zf), rotation=(0, 0, tier * 0.9))
            bpy.context.active_object.data.materials.append(mat_pine)

    # Finite exterior atmospheric haze cube (y=7..45)
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0, 24.0, 6.0))
    haze = bpy.context.active_object; haze.scale = (60.0, 34.0, 14.0); bpy.ops.object.transform_apply(scale=True)
    mat_haze = bpy.data.materials.new("Mat_ExteriorHaze")
    mat_haze.use_nodes = True
    hnt = mat_haze.node_tree; hnt.nodes.clear()
    hout = hnt.nodes.new("ShaderNodeOutputMaterial")
    hvol = hnt.nodes.new("ShaderNodeVolumeScatter")
    hvol.inputs["Color"].default_value = (0.86, 0.84, 0.72, 1.0)
    hvol.inputs["Density"].default_value = 0.036
    hvol.inputs["Anisotropy"].default_value = 0.55
    hnt.links.new(hvol.outputs["Volume"], hout.inputs["Volume"])
    haze.data.materials.append(mat_haze)

    # ---- 4. WOODEN SLAT CRATE + AIRCRAFT RUBBER TIRE ----
    mat_crate = make_pbr_mat("Mat_CrateSlats", (0.28, 0.19, 0.08), roughness=0.78, bump_strength=0.16, color_var=0.22)
    for sz in (0.10, 0.26, 0.42):
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.18, 0.52, sz))
        sl = bpy.context.active_object; sl.scale = (0.76, 0.50, 0.13); bpy.ops.object.transform_apply(scale=True)
        sl.data.materials.append(mat_crate); add_ink_outline(sl, 0.005)

    mat_tire = make_pbr_mat("Mat_RubberTire", (0.03, 0.03, 0.035), roughness=0.82, bump_scale=30, bump_strength=0.25)
    bpy.ops.mesh.primitive_cylinder_add(vertices=28, radius=0.24, depth=0.16,
                                        location=(-0.54, -0.32, 0.24), rotation=(0, math.pi / 2, math.radians(-10)))
    tire = bpy.context.active_object; tire.data.materials.append(mat_tire); add_ink_outline(tire, 0.007)
    for a in range(0, 360, 20):
        rad = math.radians(a)
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(-0.54, -0.32 + 0.242 * math.cos(rad), 0.24 + 0.242 * math.sin(rad)),
                                        rotation=(rad, 0, math.radians(-10)))
        tr = bpy.context.active_object; tr.scale = (0.15, 0.025, 0.018); bpy.ops.object.transform_apply(scale=True)
        tr.data.materials.append(mat_tire)

    # ---- 5. HERO CHARACTER: CHARLIE (Smooth Boolean Helmet Opening + Seamless Connected Arms!) ----
    c_root = bpy.data.objects.new("Charlie_Root", None)
    c_root.location = (-0.28, 0.12, 0.0)
    c_root.rotation_euler = (0, 0, math.radians(24))
    col.objects.link(c_root)
    bpy.context.view_layer.update()

    def wp(pt):
        return c_root.matrix_world @ Vector(pt)

    rz = c_root.rotation_euler.z
    mat_white = make_pbr_mat("Mat_CharSkin", (0.96, 0.95, 0.92), roughness=0.58, bump_strength=0.01, color_var=0.01)
    mat_ink = make_pbr_mat("Mat_FaceInk", (0.012, 0.012, 0.016), roughness=0.95, bump_strength=0.0, color_var=0.0)
    mat_leather = make_pbr_mat("Mat_AviatorLeather", (0.10, 0.040, 0.015), roughness=0.32, coat=0.35, bump_scale=42, bump_strength=0.10, color_var=0.14)
    mat_stitch = make_pbr_mat("Mat_BrassRing", (0.64, 0.45, 0.14), roughness=0.28, metallic=0.86, bump_strength=0.02)
    mat_goggle_rim = make_pbr_mat("Mat_GoggleBronze", (0.16, 0.08, 0.03), roughness=0.22, metallic=0.82, coat=0.45)
    mat_goggle_lens = make_pbr_mat("Mat_GoggleDarkGlass", (0.03, 0.015, 0.012), roughness=0.03, metallic=0.25, coat=1.0, bump_strength=0.0)
    mat_strap = make_pbr_mat("Mat_GoggleStrap", (0.025, 0.02, 0.02), roughness=0.55)
    mat_hair = make_pbr_mat("Mat_RedBrownHair", (0.38, 0.11, 0.03), roughness=0.50, bump_strength=0.06)
    mat_jacket = make_pbr_mat("Mat_TanFlightJacket", (0.38, 0.21, 0.048), roughness=0.64, bump_scale=28, bump_strength=0.12, sheen=0.4, color_var=0.16)
    mat_shorts = make_pbr_mat("Mat_OliveShorts", (0.17, 0.14, 0.065), roughness=0.76, bump_scale=28, bump_strength=0.10)
    mat_limb = make_pbr_mat("Mat_StickLeg", (0.025, 0.025, 0.03), roughness=0.45)
    mat_shoe = make_pbr_mat("Mat_CanvasSneaker", (0.035, 0.03, 0.03), roughness=0.65)
    mat_glove = make_pbr_mat("Mat_TanGlove", (0.50, 0.42, 0.28), roughness=0.55)

    # Blank White Head Sphere
    bpy.ops.mesh.primitive_uv_sphere_add(segments=44, ring_count=32, radius=0.30, location=wp((0, 0, 1.38)))
    head = bpy.context.active_object; head.rotation_euler = (0, 0, rz)
    for p in head.data.polygons: p.use_smooth = True
    head.data.materials.append(mat_white); add_ink_outline(head, 0.014)

    # Smooth Aviator Helmet Shell using Boolean Difference with a smooth rounded cylinder -> razor-clean curved face rim!
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=32, radius=0.324, location=wp((0, 0, 1.38)))
    helm = bpy.context.active_object; helm.rotation_euler = (0, 0, rz)
    for p in helm.data.polygons: p.use_smooth = True
    # Cutter sphere positioned front-right-low to carve a smooth circular face window!
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=24, radius=0.255, location=wp((0.06, -0.24, 1.29)))
    cutter = bpy.context.active_object
    b_mod = helm.modifiers.new("FaceCut", "BOOLEAN")
    b_mod.operation = "DIFFERENCE"
    b_mod.object = cutter
    bpy.context.view_layer.objects.active = helm
    bpy.ops.object.modifier_apply(modifier="FaceCut")
    bpy.data.objects.remove(cutter, do_unlink=True)
    helm.data.materials.append(mat_leather); add_ink_outline(helm, 0.014)

    # Left Ear Cup with concentric brass rings
    bpy.ops.mesh.primitive_cylinder_add(vertices=28, radius=0.102, depth=0.045,
                                        location=wp((-0.315, 0.0, 1.36)), rotation=(0, math.pi / 2, rz))
    cup = bpy.context.active_object; cup.data.materials.append(mat_leather); add_ink_outline(cup, 0.008)
    for mr, mnr in [(0.080, 0.010), (0.040, 0.009)]:
        bpy.ops.mesh.primitive_torus_add(major_radius=mr, minor_radius=mnr,
                                         location=wp((-0.338, 0.0, 1.36)), rotation=(0, math.pi / 2, rz))
        bpy.context.active_object.data.materials.append(mat_stitch)

    # Goggle Strap + Large Glossy Aviator Goggles perched high on front-right!
    bpy.ops.mesh.primitive_torus_add(major_radius=0.332, minor_radius=0.025,
                                     location=wp((0, 0, 1.50)), rotation=(math.radians(-12), 0, rz))
    strap = bpy.context.active_object; strap.data.materials.append(mat_strap); add_ink_outline(strap, 0.006)
    for gx in (0.02, 0.20):
        bpy.ops.mesh.primitive_torus_add(major_radius=0.095, minor_radius=0.026,
                                         location=wp((gx, -0.255, 1.55)), rotation=(math.radians(65), 0, rz + math.radians(15)))
        gr = bpy.context.active_object; gr.data.materials.append(mat_goggle_rim); add_ink_outline(gr, 0.006)
        bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=0.088, depth=0.018,
                                            location=wp((gx, -0.250, 1.55)), rotation=(math.radians(65), 0, rz + math.radians(15)))
        bpy.context.active_object.data.materials.append(mat_goggle_lens)

    # 3 Reddish-Brown Hair Bangs peeking out under helmet rim
    for bx, bz, tilt in [(-0.08, 1.48, 10), (-0.02, 1.49, 2), (0.04, 1.48, -8)]:
        bpy.ops.mesh.primitive_cone_add(vertices=12, radius1=0.032, radius2=0.008, depth=0.14,
                                        location=wp((bx, -0.295, bz)), rotation=(math.radians(172), math.radians(tilt), rz))
        bng = bpy.context.active_object; bng.data.materials.append(mat_hair); add_ink_outline(bng, 0.006)

    # Expressive Determined Face cleanly on sphere surface
    def face_dot(x, z, rx, rz_s, mat=mat_ink, rad_out=0.304):
        dz = z - 1.38
        y = -math.sqrt(max(0.01, rad_out * rad_out - x * x - dz * dz))
        bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=10, radius=1.0, location=wp((x, y, z)))
        o = bpy.context.active_object; o.scale = (rx, 0.016, rz_s); o.rotation_euler = (0, 0, rz)
        bpy.ops.object.transform_apply(scale=True); o.data.materials.append(mat)
    def face_bar(x, z, length, thick, tilt_deg, mat=mat_ink, rad_out=0.305):
        dz = z - 1.38
        y = -math.sqrt(max(0.01, rad_out * rad_out - x * x - dz * dz))
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=wp((x, y, z)))
        o = bpy.context.active_object; o.scale = (length, 0.016, thick); o.rotation_euler = (0, math.radians(tilt_deg), rz)
        bpy.ops.object.transform_apply(scale=True); o.data.materials.append(mat)

    face_dot(0.030, 1.375, 0.020, 0.024)
    face_dot(0.145, 1.380, 0.020, 0.024)
    face_bar(0.025, 1.410, 0.078, 0.015, -16)
    face_bar(0.145, 1.414, 0.078, 0.015,  14)
    face_dot(0.085, 1.288, 0.060, 0.028, mat_ink, 0.302)
    face_dot(0.085, 1.292, 0.044, 0.011, mat_white, 0.308)

    # Fitted Tan Aviator Jacket + Collar + Zipper
    bpy.ops.mesh.primitive_cylinder_add(vertices=28, radius=0.165, depth=0.44, location=wp((0, 0, 0.87)))
    jkt = bpy.context.active_object; jkt.scale = (1.12, 0.78, 1.0); jkt.rotation_euler = (0, 0, rz)
    bpy.ops.object.transform_apply(scale=True)
    bpy.ops.object.modifier_add(type="BEVEL"); jkt.modifiers["Bevel"].width = 0.03
    for p in jkt.data.polygons: p.use_smooth = True
    jkt.data.materials.append(mat_jacket); add_ink_outline(jkt, 0.011)

    bpy.ops.mesh.primitive_torus_add(major_radius=0.135, minor_radius=0.032, location=wp((0, 0, 1.08)), rotation=(0, 0, rz))
    colr = bpy.context.active_object; colr.data.materials.append(mat_jacket); add_ink_outline(colr, 0.006)
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=wp((0, -0.132, 0.87)))
    zipr = bpy.context.active_object; zipr.scale = (0.018, 0.012, 0.42); zipr.rotation_euler = (0, 0, rz)
    bpy.ops.object.transform_apply(scale=True); zipr.data.materials.append(mat_leather)

    # SEAMLESS CONNECTED ARMS (exact joint-to-joint cylinders + shoulder/elbow spheres!)
    # Right arm (screen-left) bent cleanly up to chin/chest holding wrench!
    r_sh = wp((-0.18, 0.0, 1.01))
    r_el = wp((-0.24, -0.06, 0.83))
    r_ha = wp((0.02, -0.22, 1.04))
    for pt, rad in [(r_sh, 0.058), (r_el, 0.050)]:
        bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=12, radius=rad, location=pt)
        s = bpy.context.active_object; s.data.materials.append(mat_jacket); add_ink_outline(s, 0.006)
    add_limb_seg(r_sh, r_el, 0.052, mat_jacket)
    add_limb_seg(r_el, r_ha, 0.046, mat_jacket)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=12, radius=0.056, location=r_ha)
    gh = bpy.context.active_object; gh.data.materials.append(mat_glove); add_ink_outline(gh, 0.006)

    # Left arm (screen-right) hanging down seamlessly!
    l_sh = wp((0.18, 0.0, 1.01))
    l_el = wp((0.23, -0.04, 0.79))
    l_ha = wp((0.24, -0.11, 0.58))
    for pt, rad in [(l_sh, 0.058), (l_el, 0.048)]:
        bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=12, radius=rad, location=pt)
        s = bpy.context.active_object; s.data.materials.append(mat_jacket); add_ink_outline(s, 0.006)
    add_limb_seg(l_sh, l_el, 0.052, mat_jacket)
    add_limb_seg(l_el, l_ha, 0.045, mat_jacket)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=12, radius=0.054, location=l_ha)
    gh2 = bpy.context.active_object; gh2.data.materials.append(mat_glove); add_ink_outline(gh2, 0.006)

    # Olive shorts + thin black stickman legs + black/white canvas sneakers
    for sx in (-0.088, 0.088):
        bpy.ops.mesh.primitive_cylinder_add(vertices=18, radius=0.082, depth=0.24, location=wp((sx, 0, 0.54)))
        sh = bpy.context.active_object; sh.data.materials.append(mat_shorts); add_ink_outline(sh, 0.008)
        bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=0.022, depth=0.46, location=wp((sx, 0, 0.26)))
        bpy.context.active_object.data.materials.append(mat_limb)
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=wp((sx, -0.06, 0.05)))
        sn = bpy.context.active_object; sn.scale = (0.095, 0.20, 0.075); sn.rotation_euler = (0, 0, rz)
        bpy.ops.object.transform_apply(scale=True); bpy.ops.object.modifier_add(type="BEVEL"); sn.modifiers["Bevel"].width = 0.02
        sn.data.materials.append(mat_shoe); add_ink_outline(sn, 0.006)
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=wp((sx, -0.06, 0.015)))
        sol = bpy.context.active_object; sol.scale = (0.102, 0.21, 0.022); sol.rotation_euler = (0, 0, rz)
        bpy.ops.object.transform_apply(scale=True); sol.data.materials.append(mat_white)

    # ---- 6. FOREGROUND WING V-STRUTS + 3 FORESHORTENED BAZOOKAS ----
    mat_strut = make_pbr_mat("Mat_DarkWingStrut", (0.04, 0.07, 0.04), roughness=0.35, metallic=0.75)
    mat_bz = make_pbr_mat("Mat_BazookaOlive", (0.11, 0.16, 0.07), roughness=0.36, metallic=0.65, bump_scale=45, bump_strength=0.10)
    mat_gun = make_pbr_mat("Mat_Gunmetal", (0.04, 0.04, 0.05), roughness=0.28, metallic=0.90)

    for p0, p1 in [
        (Vector((-1.5, -0.85, 0.30)), Vector((1.2, -0.35, 1.48))),
        (Vector((-1.4, -0.95, 0.12)), Vector((1.4, -0.55, 0.92))),
    ]:
        add_limb_seg(p0, p1, 0.022, mat_strut, outline=0.005)

    bz_specs = [
        (Vector((0.62, -0.68, 0.90)), Vector((0.12, 0.35, 1.32))),
        (Vector((0.92, -0.50, 1.28)), Vector((0.35, 0.65, 1.72))),
        (Vector((1.20, -0.25, 1.65)), Vector((0.65, 0.90, 2.02))),
    ]
    for p_front, p_back in bz_specs:
        v = p_front - p_back
        rot = v.to_track_quat("Z", "Y").to_euler()
        add_limb_seg(p_back, p_front, 0.046, mat_bz, outline=0.007)
        bpy.ops.mesh.primitive_cone_add(vertices=24, radius1=0.095, radius2=0.048, depth=0.20, location=p_back, rotation=rot)
        cn = bpy.context.active_object; cn.data.materials.append(mat_gun); add_ink_outline(cn, 0.006)
        for frac in (0.28, 0.58, 0.82):
            bpy.ops.mesh.primitive_cylinder_add(vertices=20, radius=0.058, depth=0.075, location=p_back + v * frac, rotation=rot)
            bpy.context.active_object.data.materials.append(mat_gun)

    # ---- 7. LIGHTING: Warm 3200K lamp + crisp golden afternoon sun ----
    l1 = bpy.data.lights.new("WarmHangarKey", type="AREA")
    l1.energy = 580.0; l1.size = 0.75; l1.color = (1.0, 0.78, 0.44)
    o1 = bpy.data.objects.new("WarmHangarKey", l1); o1.location = (0.45, 2.2, 2.20); col.objects.link(o1)

    l2 = bpy.data.lights.new("WarmSun", type="SUN")
    l2.energy = 6.0; l2.angle = math.radians(3.0); l2.color = (1.0, 0.84, 0.58)
    o2 = bpy.data.objects.new("WarmSun", l2); o2.rotation_euler = (math.radians(52), 0, math.radians(-140)); col.objects.link(o2)

    l3 = bpy.data.lights.new("FrontFill", type="AREA")
    l3.energy = 90.0; l3.size = 2.2; l3.color = (1.0, 0.92, 0.78)
    o3 = bpy.data.objects.new("FrontFill", l3); o3.location = (-1.5, -2.2, 1.8)
    o3.rotation_euler = (math.radians(60), 0, math.radians(-35)); col.objects.link(o3)

    # ---- 8. CAMERA ----
    cam_d = bpy.data.cameras.new("Cam_Hangar")
    cam_d.lens = 24.0; cam_d.sensor_width = 36.0
    cam_d.dof.use_dof = True; cam_d.dof.focus_distance = 2.10; cam_d.dof.aperture_fstop = 4.5
    cam = bpy.data.objects.new("Cam_Hangar", cam_d); col.objects.link(cam)
    cam.location = (-0.25, -1.92, 1.82)
    cam.rotation_euler = (Vector((0.02, 0.15, 1.15)) - cam.location).to_track_quat("-Z", "Y").to_euler()
    scene.camera = cam

    t0 = time.time()
    scene.render.filepath = OUT_PATH
    bpy.ops.render.render(write_still=True)
    print(f"[HANGAR MATCH V3] Rendered in {time.time()-t0:.2f}s -> {OUT_PATH}")


build_scene()
