"""1:1 Frame Match V2 — CAPTAIN (ref_captain.png, PulpSnip RmxkjitYDWY).
Built directly to /workspace/engine-research/clone/LOOKDEV.md spec.
"""
import math, os, random, sys, time
import bpy, bmesh
from mathutils import Vector, Matrix, Euler

OUT_PATH = sys.argv[-1] if sys.argv[-1].endswith(".png") else "/workspace/engine-research/clone/renders/frame_match_v2/captain_iter1.png"
ASSETS = "/workspace/engine-research/clone/assets_v2"
GEN = f"{ASSETS}/generated"
HDRI = f"{ASSETS}/hdri/kloofendal_overcast_puresky_2k.hdr"
BARREL_GLTF = f"{ASSETS}/models/barrel_03/barrel_03.gltf"


def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def set_smooth(obj):
    if obj.type == "MESH" and obj.data:
        for p in obj.data.polygons:
            p.use_smooth = True


def add_ink_outline(obj, thickness=0.014, color=(0.001, 0.002, 0.003)):
    """Rule 3 compliant Cycles inverted-hull outline (ONLY for hybrid character!)."""
    mat_name = f"Mat_Ink_{color[0]:.3f}"
    mat = bpy.data.materials.get(mat_name)
    if mat is None:
        mat = bpy.data.materials.new(mat_name)
        mat.use_nodes = True
        nt = mat.node_tree; nt.nodes.clear()
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        trans = nt.nodes.new("ShaderNodeBsdfTransparent")
        emit = nt.nodes.new("ShaderNodeEmission")
        emit.inputs["Color"].default_value = (color[0], color[1], color[2], 1.0)
        emit.inputs["Strength"].default_value = 1.0
        mix = nt.nodes.new("ShaderNodeMixShader")
        geom = nt.nodes.new("ShaderNodeNewGeometry")
        lp = nt.nodes.new("ShaderNodeLightPath")
        sub = nt.nodes.new("ShaderNodeMath"); sub.operation = "SUBTRACT"
        sub.inputs[0].default_value = 1.0
        mul = nt.nodes.new("ShaderNodeMath"); mul.operation = "MULTIPLY"
        nt.links.new(geom.outputs["Backfacing"], sub.inputs[1])
        nt.links.new(lp.outputs["Is Camera Ray"], mul.inputs[0])
        nt.links.new(sub.outputs["Value"], mul.inputs[1])
        nt.links.new(mul.outputs["Value"], mix.inputs["Fac"])
        nt.links.new(trans.outputs["BSDF"], mix.inputs[1])
        nt.links.new(emit.outputs["Emission"], mix.inputs[2])
        nt.links.new(mix.outputs["Shader"], out.inputs["Surface"])

    if len(obj.data.materials) == 0:
        obj.data.materials.append(bpy.data.materials.new("Mat_Default"))
    idx = len(obj.data.materials)
    obj.data.materials.append(mat)
    mod = obj.modifiers.new("InkOutline", "SOLIDIFY")
    mod.thickness = thickness
    mod.offset = 1.0
    mod.use_flip_normals = True
    mod.material_offset = idx
    mod.use_rim = False
    return mod


def make_pbr(name, color, roughness=0.5, metallic=0.0, bump_scale=20.0, bump_strength=0.0, coat=0.0, sheen=0.0):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = coat
    if "Sheen Weight" in bsdf.inputs:
        bsdf.inputs["Sheen Weight"].default_value = sheen
    if bump_strength > 0:
        tc = nt.nodes.new("ShaderNodeTexCoord")
        noise = nt.nodes.new("ShaderNodeTexNoise")
        noise.inputs["Scale"].default_value = bump_scale
        noise.inputs["Detail"].default_value = 6.0
        bump = nt.nodes.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value = bump_strength
        bump.inputs["Distance"].default_value = 0.02
        nt.links.new(tc.outputs["Object"], noise.inputs["Vector"])
        nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
        nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def make_mud_material():
    mat = bpy.data.materials.new("Mat_PhotorealMud")
    mat.use_nodes = True
    nt = mat.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")

    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (18.0, 18.0, 1.0)
    nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])

    # Poly Haven brown_mud_03 maps
    tex_d = nt.nodes.new("ShaderNodeTexImage")
    tex_d.image = bpy.data.images.load(f"{ASSETS}/textures/brown_mud_03/Diffuse.jpg", check_existing=True)
    nt.links.new(mp.outputs["Vector"], tex_d.inputs["Vector"])

    # Natural earthy wet brown mud matching ref ground (#554b42 -> #63584b)
    hsv = nt.nodes.new("ShaderNodeHueSaturation")
    hsv.inputs["Saturation"].default_value = 0.82
    hsv.inputs["Value"].default_value = 0.56
    nt.links.new(tex_d.outputs["Color"], hsv.inputs["Color"])

    mix_cool = nt.nodes.new("ShaderNodeMix")
    mix_cool.data_type = "RGBA"
    mix_cool.blend_type = "MULTIPLY"
    mix_cool.inputs["Factor"].default_value = 0.65
    mix_cool.inputs["B"].default_value = (0.76, 0.62, 0.49, 1.0)
    nt.links.new(hsv.outputs["Color"], mix_cool.inputs["A"])

    # Far grassy strip blend based on Object Y > 4.5m
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], sep.inputs["Vector"])
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value = 3.2
    mr.inputs["From Max"].default_value = 7.5
    mr.clamp = True
    nt.links.new(sep.outputs["Y"], mr.inputs["Value"])

    # Grassy noise breakup
    gnoise = nt.nodes.new("ShaderNodeTexNoise")
    gnoise.inputs["Scale"].default_value = 1.4
    gnoise.inputs["Detail"].default_value = 5.0
    nt.links.new(tc.outputs["Object"], gnoise.inputs["Vector"])
    gmul = nt.nodes.new("ShaderNodeMath"); gmul.operation = "MULTIPLY"
    nt.links.new(mr.outputs["Result"], gmul.inputs[0])
    nt.links.new(gnoise.outputs["Fac"], gmul.inputs[1])

    mix_grass = nt.nodes.new("ShaderNodeMix")
    mix_grass.data_type = "RGBA"
    mix_grass.inputs["B"].default_value = (0.16, 0.21, 0.095, 1.0)
    nt.links.new(gmul.outputs["Value"], mix_grass.inputs["Factor"])
    nt.links.new(mix_cool.outputs["Result"], mix_grass.inputs["A"])
    nt.links.new(mix_grass.outputs["Result"], bsdf.inputs["Base Color"])

    # Roughness with wet puddle modulation
    tex_r = nt.nodes.new("ShaderNodeTexImage")
    tex_r.image = bpy.data.images.load(f"{ASSETS}/textures/brown_mud_03/Rough.jpg", check_existing=True)
    tex_r.image.colorspace_settings.name = "Non-Color"
    nt.links.new(mp.outputs["Vector"], tex_r.inputs["Vector"])
    rmap = nt.nodes.new("ShaderNodeMapRange")
    rmap.inputs["From Min"].default_value = 0.2
    rmap.inputs["From Max"].default_value = 0.9
    rmap.inputs["To Min"].default_value = 0.22
    rmap.inputs["To Max"].default_value = 0.78
    rmap.clamp = True
    nt.links.new(tex_r.outputs["Color"], rmap.inputs["Value"])
    nt.links.new(rmap.outputs["Result"], bsdf.inputs["Roughness"])

    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = 0.25
        bsdf.inputs["Coat Roughness"].default_value = 0.18

    # Normal map
    tex_n = nt.nodes.new("ShaderNodeTexImage")
    tex_n.image = bpy.data.images.load(f"{ASSETS}/textures/brown_mud_03/nor_gl.jpg", check_existing=True)
    tex_n.image.colorspace_settings.name = "Non-Color"
    nt.links.new(mp.outputs["Vector"], tex_n.inputs["Vector"])
    nmap = nt.nodes.new("ShaderNodeNormalMap")
    nmap.inputs["Strength"].default_value = 1.25
    nt.links.new(tex_n.outputs["Color"], nmap.inputs["Color"])
    nt.links.new(nmap.outputs["Normal"], bsdf.inputs["Normal"])

    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def make_p51_blue_material():
    mat = bpy.data.materials.new("Mat_P51_Fuselage")
    mat.use_nodes = True
    nt = mat.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")

    tc = nt.nodes.new("ShaderNodeTexCoord")
    tex_a = nt.nodes.new("ShaderNodeTexImage")
    tex_a.image = bpy.data.images.load(f"{GEN}/p51_fuselage_albedo.png", check_existing=True)
    nt.links.new(tc.outputs["UV"], tex_a.inputs["Vector"])
    nt.links.new(tex_a.outputs["Color"], bsdf.inputs["Base Color"])

    # Combine with Poly Haven blue_metal_plate roughness
    tex_r = nt.nodes.new("ShaderNodeTexImage")
    tex_r.image = bpy.data.images.load(f"{ASSETS}/textures/blue_metal_plate/Rough.jpg", check_existing=True)
    tex_r.image.colorspace_settings.name = "Non-Color"
    rmap = nt.nodes.new("ShaderNodeMapRange")
    rmap.inputs["To Min"].default_value = 0.22
    rmap.inputs["To Max"].default_value = 0.48
    nt.links.new(tex_r.outputs["Color"], rmap.inputs["Value"])
    nt.links.new(rmap.outputs["Result"], bsdf.inputs["Roughness"])

    bsdf.inputs["Metallic"].default_value = 0.52
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = 0.35
        bsdf.inputs["Coat Roughness"].default_value = 0.20

    # Rivet & panel bump
    tex_b = nt.nodes.new("ShaderNodeTexImage")
    tex_b.image = bpy.data.images.load(f"{GEN}/p51_fuselage_bump.png", check_existing=True)
    tex_b.image.colorspace_settings.name = "Non-Color"
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.45
    bump.inputs["Distance"].default_value = 0.008
    nt.links.new(tc.outputs["UV"], tex_b.inputs["Vector"])
    nt.links.new(tex_b.outputs["Color"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])

    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def make_silver_wing_material():
    mat = bpy.data.materials.new("Mat_P51_SilverWing")
    mat.use_nodes = True
    nt = mat.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")

    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (3.5, 3.5, 1.0)
    nt.links.new(tc.outputs["Generated"], mp.inputs["Vector"])

    tex_d = nt.nodes.new("ShaderNodeTexImage")
    tex_d.image = bpy.data.images.load(f"{ASSETS}/textures/metal_plate_02/Diffuse.jpg", check_existing=True)
    nt.links.new(mp.outputs["Vector"], tex_d.inputs["Vector"])
    hsv = nt.nodes.new("ShaderNodeHueSaturation")
    hsv.inputs["Saturation"].default_value = 0.15
    hsv.inputs["Value"].default_value = 2.65
    nt.links.new(tex_d.outputs["Color"], hsv.inputs["Color"])
    nt.links.new(hsv.outputs["Color"], bsdf.inputs["Base Color"])

    bsdf.inputs["Metallic"].default_value = 0.48
    bsdf.inputs["Roughness"].default_value = 0.20

    tex_n = nt.nodes.new("ShaderNodeTexImage")
    tex_n.image = bpy.data.images.load(f"{ASSETS}/textures/metal_plate_02/nor_gl.jpg", check_existing=True)
    tex_n.image.colorspace_settings.name = "Non-Color"
    nt.links.new(mp.outputs["Vector"], tex_n.inputs["Vector"])
    nmap = nt.nodes.new("ShaderNodeNormalMap")
    nmap.inputs["Strength"].default_value = 0.35
    nt.links.new(tex_n.outputs["Color"], nmap.inputs["Color"])
    nt.links.new(nmap.outputs["Normal"], bsdf.inputs["Normal"])

    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def make_tire_material():
    mat = bpy.data.materials.new("Mat_AircraftTire")
    mat.use_nodes = True
    nt = mat.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (0.035, 0.04, 0.045, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.78

    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (4.0, 2.0, 1.0)
    nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])
    tex_b = nt.nodes.new("ShaderNodeTexImage")
    tex_b.image = bpy.data.images.load(f"{GEN}/tire_tread_bump.png", check_existing=True)
    tex_b.image.colorspace_settings.name = "Non-Color"
    nt.links.new(mp.outputs["Vector"], tex_b.inputs["Vector"])
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 1.0
    bump.inputs["Distance"].default_value = 0.025
    nt.links.new(tex_b.outputs["Color"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def make_pine_card_material():
    mat = bpy.data.materials.new("Mat_PineCard")
    mat.use_nodes = True
    nt = mat.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = 0.88
    trans = nt.nodes.new("ShaderNodeBsdfTransparent")
    mix = nt.nodes.new("ShaderNodeMixShader")

    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(f"{GEN}/pine_branch_rgba.png", check_existing=True)

    # Cool blue-green conifer tint matching ref pines (#58747e under haze)
    hsv = nt.nodes.new("ShaderNodeHueSaturation")
    hsv.inputs["Saturation"].default_value = 0.98
    hsv.inputs["Value"].default_value = 0.92
    nt.links.new(tex.outputs["Color"], hsv.inputs["Color"])
    nt.links.new(hsv.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(tex.outputs["Alpha"], mix.inputs["Fac"])
    nt.links.new(trans.outputs["BSDF"], mix.inputs[1])
    nt.links.new(bsdf.outputs["BSDF"], mix.inputs[2])
    nt.links.new(mix.outputs["Shader"], out.inputs["Surface"])
    return mat


def build_conifer_tree(loc, height, seed, mat_bark, mat_card):
    rng = random.Random(seed)
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new()
    w = height * 0.62 * rng.uniform(0.88, 1.14)
    # 3 crossed full-tree open-branch spruce alpha cards
    for k in range(3):
        ang = (k / 3.0) * math.pi + rng.uniform(-0.3, 0.3)
        dx, dy = math.cos(ang) * w * 0.5, math.sin(ang) * w * 0.5
        v0 = bm.verts.new((-dx, -dy, 0.0))
        v1 = bm.verts.new(( dx,  dy, 0.0))
        v2 = bm.verts.new(( dx,  dy, height))
        v3 = bm.verts.new((-dx, -dy, height))
        f = bm.faces.new((v0, v1, v2, v3))
        for loop, uv in zip(f.loops, [(0, 0), (1, 0), (1, 1), (0, 1)]):
            loop[uv_layer].uv = uv
    mesh = bpy.data.meshes.new(f"PineFoliage_{seed}")
    bm.to_mesh(mesh); bm.free()
    fobj = bpy.data.objects.new(f"PineFoliage_{seed}", mesh)
    fobj.location = loc
    fobj.data.materials.append(mat_card)
    bpy.context.scene.collection.objects.link(fobj)
    return fobj


def build_p51_mustang():
    """Ultra-detailed multi-part WWII P-51 Mustang fighter plane (NO cartoon outlines!)."""
    root = bpy.data.objects.new("P51_Root", None)
    bpy.context.scene.collection.objects.link(root)

    mat_blue = make_p51_blue_material()
    mat_silver = make_silver_wing_material()
    mat_chrome = make_pbr("Mat_Chrome", (0.82, 0.86, 0.92), roughness=0.14, metallic=0.96)
    mat_white = make_pbr("Mat_PlaneWhite", (0.88, 0.91, 0.95), roughness=0.35, metallic=0.10)
    # Flush dark charcoal blade with crisp painted white tip stripe (local Z in 1.70..1.86)
    mat_prop = bpy.data.materials.new("Mat_PropBlade")
    mat_prop.use_nodes = True
    pnt = mat_prop.node_tree; pnt.nodes.clear()
    pout = pnt.nodes.new("ShaderNodeOutputMaterial")
    pbsdf = pnt.nodes.new("ShaderNodeBsdfPrincipled")
    pbsdf.inputs["Roughness"].default_value = 0.44
    pbsdf.inputs["Metallic"].default_value = 0.18
    ptc = pnt.nodes.new("ShaderNodeTexCoord")
    psep = pnt.nodes.new("ShaderNodeSeparateXYZ")
    pnt.links.new(ptc.outputs["Object"], psep.inputs["Vector"])
    pcr = pnt.nodes.new("ShaderNodeValToRGB")
    pcr.color_ramp.interpolation = "CONSTANT"
    pcr.color_ramp.elements[0].position = 0.0
    pcr.color_ramp.elements[0].color = (0.032, 0.044, 0.066, 1.0)
    e1 = pcr.color_ramp.elements.new(0.84)
    e1.color = (0.86, 0.90, 0.94, 1.0)
    e2 = pcr.color_ramp.elements.new(0.92)
    e2.color = (0.032, 0.044, 0.066, 1.0)
    pmr = pnt.nodes.new("ShaderNodeMapRange")
    pmr.inputs["From Min"].default_value = 0.28
    pmr.inputs["From Max"].default_value = 2.02
    pmr.clamp = True
    pnt.links.new(psep.outputs["Z"], pmr.inputs["Value"])
    pnt.links.new(pmr.outputs["Result"], pcr.inputs["Fac"])
    pnt.links.new(pcr.outputs["Color"], pbsdf.inputs["Base Color"])
    pnt.links.new(pbsdf.outputs["BSDF"], pout.inputs["Surface"])
    mat_dark = make_pbr("Mat_DarkGunmetal", (0.04, 0.05, 0.065), roughness=0.52, metallic=0.75)
    mat_tire = make_tire_material()

    def attach(obj, mat=None):
        obj.parent = root
        set_smooth(obj)
        if mat:
            obj.data.materials.append(mat)
        return obj

    # 1. Sculpted lofted fuselage (+X = nose, Z = up)
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new()
    stations = [
        # (x, ry_halfwidth, rz_top, rz_bot)
        (-3.6, 0.36, 0.48, -0.35),
        (-2.2, 0.46, 0.62, -0.45),
        (-0.8, 0.50, 0.68, -0.50),
        ( 0.5, 0.49, 0.64, -0.48),
        ( 1.6, 0.44, 0.54, -0.42),
        ( 2.3, 0.39, 0.43, -0.37),
        ( 2.65, 0.36, 0.36, -0.36),
    ]
    n_seg = 36
    rings = []
    for si, (x, ry, rzt, rzb) in enumerate(stations):
        ring = []
        for k in range(n_seg):
            ang = 2 * math.pi * k / n_seg
            y = ry * math.cos(ang)
            s = math.sin(ang)
            z = (rzt * s) if s >= 0 else (-rzb * s)
            ring.append(bm.verts.new((x, y, z)))
        rings.append(ring)
    for si in range(len(rings) - 1):
        u0 = si / (len(rings) - 1)
        u1 = (si + 1) / (len(rings) - 1)
        for k in range(n_seg):
            kn = (k + 1) % n_seg
            f = bm.faces.new((rings[si][k], rings[si + 1][k], rings[si + 1][kn], rings[si][kn]))
            v0, v1 = k / n_seg, (k + 1) / n_seg
            for loop, uv in zip(f.loops, [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]):
                loop[uv_layer].uv = uv
    fmesh = bpy.data.meshes.new("P51_Fuselage")
    bm.to_mesh(fmesh); bm.free()
    fobj = bpy.data.objects.new("P51_Fuselage", fmesh)
    bpy.context.scene.collection.objects.link(fobj)
    attach(fobj, mat_blue)

    # Raised metallic cowling collar rings + rivet bolts behind spinner (very prominent in ref!)
    for rx, rad, dep, m in [(2.58, 0.375, 0.09, mat_chrome), (2.42, 0.392, 0.055, mat_white), (2.28, 0.405, 0.04, mat_chrome)]:
        bpy.ops.mesh.primitive_cylinder_add(vertices=36, radius=rad, depth=dep, location=(rx, 0, 0.01), rotation=(0, math.pi / 2, 0))
        attach(bpy.context.active_object, m)

    # 6 sculpted exhaust stacks on left flank (visible in ref along upper nose!)
    for i in range(6):
        ex = 0.95 + i * 0.22
        bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=0.042, depth=0.16,
                                            location=(ex, -0.44, 0.16),
                                            rotation=(math.radians(78), 0, math.radians(-18)))
        attach(bpy.context.active_object, mat_dark)
    # Exhaust shroud bar
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(1.50, -0.43, 0.15))
    sh = bpy.context.active_object; sh.scale = (1.42, 0.07, 0.13)
    attach(sh, mat_dark)

    # Flush crisp white winged "W" insignia decal on camera-facing left nose cheek!
    mat_w = bpy.data.materials.new("Mat_P51_WDecal")
    mat_w.use_nodes = True
    wnt = mat_w.node_tree; wnt.nodes.clear()
    wout = wnt.nodes.new("ShaderNodeOutputMaterial")
    wtr = wnt.nodes.new("ShaderNodeBsdfTransparent")
    wbs = wnt.nodes.new("ShaderNodeBsdfPrincipled"); wbs.inputs["Roughness"].default_value = 0.42
    wmx = wnt.nodes.new("ShaderNodeMixShader")
    wtx = wnt.nodes.new("ShaderNodeTexImage")
    wtx.image = bpy.data.images.load(f"{GEN}/p51_w_decal.png", check_existing=True)
    wnt.links.new(wtx.outputs["Color"], wbs.inputs["Base Color"])
    wnt.links.new(wtx.outputs["Alpha"], wmx.inputs["Fac"])
    wnt.links.new(wtr.outputs["BSDF"], wmx.inputs[1])
    wnt.links.new(wbs.outputs["BSDF"], wmx.inputs[2])
    wnt.links.new(wmx.outputs["Shader"], wout.inputs["Surface"])
    bpy.ops.mesh.primitive_plane_add(size=0.68, location=(1.68, -0.455, -0.08), rotation=(math.pi / 2, 0, 0))
    wdec = bpy.context.active_object
    wdec.visible_shadow = False
    attach(wdec, mat_w)

    # 2. MASSIVE METALLIC SPINNER CONE (with white rings + chrome tip cap!)
    bm = bmesh.new()
    sp_stations = [
        (2.65, 0.365),
        (2.82, 0.355),
        (3.05, 0.315),
        (3.26, 0.235),
        (3.42, 0.135),
        (3.52, 0.055),
        (3.56, 0.008),
    ]
    sp_rings = []
    for x, r in sp_stations:
        sp_rings.append([bm.verts.new((x, r * math.cos(2 * math.pi * k / 36), r * math.sin(2 * math.pi * k / 36))) for k in range(36)])
    for si in range(len(sp_rings) - 1):
        for k in range(36):
            kn = (k + 1) % 36
            bm.faces.new((sp_rings[si][k], sp_rings[si + 1][k], sp_rings[si + 1][kn], sp_rings[si][kn]))
    smesh = bpy.data.meshes.new("P51_Spinner")
    bm.to_mesh(smesh); bm.free()
    sobj = bpy.data.objects.new("P51_Spinner", smesh)
    bpy.context.scene.collection.objects.link(sobj)
    attach(sobj, mat_blue)

    # Chrome tip & white concentric bands on spinner
    bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=16, radius=0.14, location=(3.41, 0, 0))
    tip = bpy.context.active_object; tip.scale = (1.15, 0.96, 0.96)
    attach(tip, mat_chrome)
    for bx, br in [(3.18, 0.278), (2.78, 0.365)]:
        bpy.ops.mesh.primitive_torus_add(major_radius=br, minor_radius=0.014, location=(bx, 0, 0), rotation=(0, math.pi / 2, 0))
        attach(bpy.context.active_object, mat_white)

    # 3. 4 HUGE BROAD AIRFOIL PROPELLER BLADES parented to PropHub for real Cycles rotational motion blur!
    prop_hub = bpy.data.objects.new("PropHub", None)
    prop_hub.location = (2.86, 0, 0)
    prop_hub.parent = root
    bpy.context.scene.collection.objects.link(prop_hub)
    prop_hub.rotation_euler = (math.radians(-6.5), 0, 0)
    prop_hub.keyframe_insert(data_path="rotation_euler", frame=0)
    prop_hub.rotation_euler = (math.radians(6.5), 0, 0)
    prop_hub.keyframe_insert(data_path="rotation_euler", frame=2)
    # Angles in YZ plane around X-axis:
    #   +Y is screen-right-ish, -Y is screen-left-ish, +Z is up, -Z is down
    #   Ref blades: upper-left (~132°), lower-left HERO (~226°), lower-right (~318°), upper-right (~44°)
    blade_angles = [130, 224, 316, 42]
    for bi, deg in enumerate(blade_angles):
        rad = math.radians(deg)
        # Sculpt paddle airfoil blade along local +Z, then rotate around X
        bm = bmesh.new()
        b_stations = [
            (0.28, 0.068, 0.045, 0.36),
            (0.55, 0.185, 0.034, 0.28),
            (0.95, 0.245, 0.026, 0.22),
            (1.38, 0.235, 0.020, 0.16),
            (1.72, 0.185, 0.014, 0.12),
            (1.92, 0.115, 0.010, 0.08),
            (2.02, 0.024, 0.006, 0.05),
        ]
        b_rings = []
        for r_dist, half_w, half_t, twist in b_stations:
            ring = []
            for k in range(16):
                a = 2 * math.pi * k / 16
                lx = half_t * math.sin(a)
                ly = half_w * math.cos(a)
                # Pitch twist
                rx = lx * math.cos(twist) - ly * math.sin(twist)
                ry = lx * math.sin(twist) + ly * math.cos(twist)
                ring.append(bm.verts.new((rx, ry, r_dist)))
            b_rings.append(ring)
        for si in range(len(b_rings) - 1):
            for k in range(16):
                kn = (k + 1) % 16
                bm.faces.new((b_rings[si][k], b_rings[si + 1][k], b_rings[si + 1][kn], b_rings[si][kn]))
        bmesh_obj = bpy.data.meshes.new(f"PropBlade_{bi}")
        bm.to_mesh(bmesh_obj); bm.free()
        bobj = bpy.data.objects.new(f"PropBlade_{bi}", bmesh_obj)
        bpy.context.scene.collection.objects.link(bobj)
        bobj.location = (0, 0, 0)
        bobj.rotation_euler = (rad, 0, 0)
        bobj.parent = prop_hub; set_smooth(bobj); bobj.data.materials.append(mat_prop)

        # Chrome hub cuff collar at blade root
        bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=0.085, depth=0.18, location=(0, -0.36 * math.sin(rad), 0.36 * math.cos(rad)))
        cuff = bpy.context.active_object
        cuff.rotation_euler = (rad, 0, 0)
        cuff.parent = prop_hub; set_smooth(cuff); cuff.data.materials.append(mat_chrome)

        # Tip stripe is now cleanly shader-masked directly on the airfoil blade!

    # 4. DETAILED SWEPT SILVER METALLIC WINGS (left & right!)
    for sgn in (-1, 1):
        bm = bmesh.new()
        w_stations = [
            (0.45 * sgn, -0.45, 0.85, -0.26,  0.02),
            (1.90 * sgn, -0.40, 0.72, -0.24,  0.00),
            (3.60 * sgn, -0.30, 0.56, -0.20, -0.02),
            (4.90 * sgn, -0.15, 0.38, -0.16, -0.04),
        ]
        w_rings = []
        for y, x0, x1, zbot, ztop in w_stations:
            xc = 0.5 * (x0 + x1); xr = 0.5 * (x1 - x0)
            zc = 0.5 * (zbot + ztop); zr = 0.5 * (ztop - zbot)
            ring = []
            for k in range(20):
                a = 2 * math.pi * k / 20
                ring.append(bm.verts.new((xc + xr * math.cos(a), y, zc + zr * math.sin(a))))
            w_rings.append(ring)
        for si in range(len(w_rings) - 1):
            for k in range(20):
                kn = (k + 1) % 20
                bm.faces.new((w_rings[si][k], w_rings[si + 1][k], w_rings[si + 1][kn], w_rings[si][kn]))
        wmesh = bpy.data.meshes.new(f"P51_Wing_{sgn}")
        bm.to_mesh(wmesh); bm.free()
        wobj = bpy.data.objects.new(f"P51_Wing_{sgn}", wmesh)
        bpy.context.scene.collection.objects.link(wobj)
        attach(wobj, mat_silver)

        # 3 .50-cal gun muzzles on leading edge
        for gi in range(3):
            gy = sgn * (2.55 + gi * 0.24)
            bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=0.024, depth=0.22,
                                                location=(0.72, gy, -0.22), rotation=(0, math.pi / 2, 0))
            attach(bpy.context.active_object, mat_dark)

    # 5. DETAILED HYDRAULIC LANDING GEAR STRUTS + TREADED TIRES (left & right!)
    for sgn in (-1, 1):
        gy = sgn * 1.66
        gx = 0.48
        # Main upper oleo housing
        bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=0.058, depth=0.72, location=(gx, gy, -0.68))
        attach(bpy.context.active_object, mat_silver)
        # Dual telescoping chrome pistons + scissor torque link (matching ref's crisp mechanical gear!)
        bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=0.038, depth=0.52, location=(gx, gy, -1.12))
        attach(bpy.context.active_object, mat_chrome)
        bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=0.018, depth=0.88, location=(gx + 0.08, gy - sgn * 0.06, -0.84))
        attach(bpy.context.active_object, mat_chrome)
        # Diagonal brace strut
        bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=0.026, depth=0.82,
                                            location=(gx - 0.14, gy - sgn * 0.18, -0.78),
                                            rotation=(sgn * math.radians(24), math.radians(-16), 0))
        attach(bpy.context.active_object, mat_chrome)
        # Gear door fairing beside strut
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(gx - 0.04, gy + sgn * 0.10, -0.72))
        door = bpy.context.active_object; door.scale = (0.34, 0.025, 0.72)
        attach(door, mat_silver)
        # Treaded rubber tire (torus + solid core)
        tx, ty, tz = gx + 0.02, gy + sgn * 0.14, -1.32
        bpy.ops.mesh.primitive_torus_add(major_radius=0.25, minor_radius=0.145, major_segments=32, minor_segments=18,
                                         location=(tx, ty, tz), rotation=(math.pi / 2, 0, 0))
        attach(bpy.context.active_object, mat_tire)
        # Metallic wheel rim hub
        bpy.ops.mesh.primitive_cylinder_add(vertices=20, radius=0.17, depth=0.22,
                                            location=(tx, ty, tz), rotation=(math.pi / 2, 0, 0))
        attach(bpy.context.active_object, mat_chrome)

    # Position the P-51 in world space to match ref_captain.png 1:1
    # Taildragger pitch up +10°, yaw -36° (nose pointing toward camera-right-front)
    root.location = (-0.66, 4.18, 1.55)
    root.scale = (0.95, 0.95, 0.95)
    root.rotation_euler = (math.radians(2.0), math.radians(-10.5), math.radians(-47.5))
    return root


def build_captain():
    """Hybrid stylized 3D Captain with 2D alpha face sprite, sculpted hair/gloves/scarf, and 6px dark navy outline."""
    root = bpy.data.objects.new("Captain_Root", None)
    bpy.context.scene.collection.objects.link(root)

    mat_head = make_pbr("Mat_CapHead", (0.75, 0.71, 0.68), roughness=0.78)
    mat_hair = make_pbr("Mat_CapHair", (0.001, 0.002, 0.003), roughness=0.78)
    mat_jacket = make_pbr("Mat_CapJacket", (0.008, 0.056, 0.225), roughness=0.80, bump_scale=55.0, bump_strength=0.10, sheen=0.30)
    mat_scarf = make_pbr("Mat_CapScarf", (0.58, 0.72, 0.88), roughness=0.48, sheen=0.85, bump_scale=18.0, bump_strength=0.16)
    mat_white = make_pbr("Mat_CapWhite", (0.82, 0.85, 0.89), roughness=0.58)
    mat_belt = make_pbr("Mat_CapBelt", (0.02, 0.025, 0.032), roughness=0.45)
    mat_buckle = make_pbr("Mat_CapBuckle", (0.78, 0.82, 0.88), roughness=0.18, metallic=0.92)
    mat_leg = make_pbr("Mat_CapLeg", (0.015, 0.02, 0.028), roughness=0.65)

    def part(obj, mat, outline=0.011, parent=root):
        obj.parent = parent
        set_smooth(obj)
        obj.data.materials.append(mat)
        if outline > 0:
            add_ink_outline(obj, thickness=outline)
        return obj

    # --- 1. HEAD (slightly tapered rounded-cube squircle, exact ref silhouette!) ---
    head_empty = bpy.data.objects.new("Head_Group", None)
    head_empty.location = (0, 0, 1.38)
    head_empty.rotation_euler = (math.radians(-3), math.radians(3.5), math.radians(4))
    head_empty.parent = root
    bpy.context.scene.collection.objects.link(head_empty)

    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0, 0, 0))
    head = bpy.context.active_object
    head.scale = (0.49, 0.36, 0.39)
    bpy.ops.object.transform_apply(scale=True)
    # Slight jaw taper
    for v in head.data.vertices:
        if v.co.z < 0:
            v.co.x *= 0.92
    bev = head.modifiers.new("Bevel", "BEVEL")
    bev.width = 0.085; bev.segments = 5
    part(head, mat_head, outline=0.026, parent=head_empty)

    # --- 2. CRISP 2D ALPHA FACE SPRITE FLUSH ON FRONT (-Y) OF BLANK HEAD ---
    mat_face = bpy.data.materials.new("Mat_CapFace2D")
    mat_face.use_nodes = True
    nt = mat_face.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    trans = nt.nodes.new("ShaderNodeBsdfTransparent")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = 0.72
    mix = nt.nodes.new("ShaderNodeMixShader")
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(f"{GEN}/face_captain_laugh.png", check_existing=True)
    tex.extension = "CLIP"
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(tex.outputs["Alpha"], mix.inputs["Fac"])
    nt.links.new(trans.outputs["BSDF"], mix.inputs[1])
    nt.links.new(bsdf.outputs["BSDF"], mix.inputs[2])
    nt.links.new(mix.outputs["Shader"], out.inputs["Surface"])

    bpy.ops.mesh.primitive_plane_add(size=0.415, location=(0.0, -0.184, -0.018), rotation=(math.pi / 2, 0, 0))
    fplane = bpy.context.active_object
    fplane.scale = (1.05, 0.96, 1.0)
    fplane.data.materials.append(mat_face)
    fplane.visible_shadow = False
    fplane.parent = head_empty

    # --- 3. SCULPTED SWOOPED BLACK HAIR (full left crown + right wave part!) ---
    # Bold, tall jet-black cartoon pompadour hair matching ref_captain.png silhouette!
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(-0.01, 0.005, 0.205))
    hcap = bpy.context.active_object
    hcap.scale = (0.54, 0.46, 0.24)
    bpy.ops.object.transform_apply(scale=True)
    for v in hcap.data.vertices:
        if v.co.z > 0.22:
            if v.co.x < 0:
                v.co.z += 0.095  # tall rounded pompadour crown on screen-left!
                v.co.x -= 0.02
            else:
                v.co.z += 0.015
        if v.co.y < 0 and v.co.x > 0.04 and v.co.z < 0.22:
            v.co.z += 0.065  # crisp curved wave notch on right forehead!
    sub = hcap.modifiers.new("Subsurf", "SUBSURF"); sub.levels = 3; sub.render_levels = 3
    part(hcap, mat_hair, outline=0.016, parent=head_empty)

    # Left & right sideburns
    for sx in (-0.215, 0.215):
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(sx, -0.03, 0.09))
        sb = bpy.context.active_object; sb.scale = (0.045, 0.18, 0.18)
        bpy.ops.object.transform_apply(scale=True)
        bsb = sb.modifiers.new("Bevel", "BEVEL"); bsb.width = 0.015; bsb.segments = 2
        part(sb, mat_hair, outline=0.008, parent=head_empty)

    # --- 4. DOUBLE-BREASTED NAVY TUNIC & SHORTS ---
    bpy.ops.mesh.primitive_cylinder_add(vertices=28, radius=0.165, depth=0.44, location=(0, 0, 0.90))
    torso = bpy.context.active_object; torso.scale = (1.12, 0.76, 1.0)
    bpy.ops.object.transform_apply(scale=True)
    # Taper shoulders slightly narrower than hem
    for v in torso.data.vertices:
        if v.co.z > 0.95:
            v.co.x *= 0.95
    part(torso, mat_jacket, outline=0.010)

    # 2 columns of 3 crisp white buttons on jacket front
    for bx in (-0.055, 0.055):
        for bz in (0.98, 0.90, 0.82):
            bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=8, radius=0.013, location=(bx, -0.128, bz))
            part(bpy.context.active_object, mat_white, outline=0.003)

    # Black leather belt + silver buckle
    bpy.ops.mesh.primitive_cylinder_add(vertices=28, radius=0.172, depth=0.052, location=(0, 0, 0.725))
    belt = bpy.context.active_object; belt.scale = (1.12, 0.78, 1.0)
    part(belt, mat_belt, outline=0.005)
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, -0.138, 0.725))
    buck = bpy.context.active_object; buck.scale = (0.062, 0.022, 0.058)
    part(buck, mat_buckle, outline=0.004)

    # Blue shorts (two slightly splayed trouser legs!)
    for sx in (-0.088, 0.088):
        bpy.ops.mesh.primitive_cylinder_add(vertices=20, radius=0.072, depth=0.22, location=(sx, 0, 0.59))
        sh = bpy.context.active_object; sh.scale = (1.05, 0.90, 1.0)
        part(sh, mat_jacket, outline=0.008)

    # --- 5. FLOWING SILK AVIATOR SCARF (neck wrap + knotted loop + draped chest tail!) ---
    bpy.ops.mesh.primitive_torus_add(major_radius=0.135, minor_radius=0.052, major_segments=28, minor_segments=14,
                                     location=(0, -0.01, 1.135), rotation=(math.radians(8), math.radians(-5), 0))
    sc_neck = bpy.context.active_object; sc_neck.scale = (1.08, 0.88, 0.85)
    part(sc_neck, mat_scarf, outline=0.008)

    # Multi-fold flowing silk aviator scarf tail with organic billowing folds!
    bm = bmesh.new()
    rows, cols = 20, 10
    grid = []
    for r in range(rows):
        t = r / (rows - 1)
        row = []
        cx = 0.015 + 0.135 * t + 0.028 * math.sin(t * 6.5)
        cy = -0.132 - 0.052 * math.sin(t * math.pi * 0.85) - 0.022 * t
        cz = 1.13 - 0.34 * t
        half_w = 0.045 + 0.048 * math.sin(t * math.pi * 0.9) * (1.0 - 0.25 * t)
        for c in range(cols):
            u = (c / (cols - 1)) * 2.0 - 1.0
            fold = 0.022 * math.sin(u * math.pi * 2.5 + t * 5.5) + 0.010 * math.cos(u * math.pi * 4.0)
            row.append(bm.verts.new((cx + u * half_w, cy + fold, cz + 0.012 * math.sin(u * 3.0))))
        grid.append(row)
    for r in range(rows - 1):
        for c in range(cols - 1):
            bm.faces.new((grid[r][c], grid[r][c + 1], grid[r + 1][c + 1], grid[r + 1][c]))
    sc_mesh = bpy.data.meshes.new("Scarf_Tail")
    bm.to_mesh(sc_mesh); bm.free()
    sc_obj = bpy.data.objects.new("Scarf_Tail", sc_mesh)
    bpy.context.scene.collection.objects.link(sc_obj)
    sol = sc_obj.modifiers.new("Thick", "SOLIDIFY"); sol.thickness = 0.016
    part(sc_obj, mat_scarf, outline=0.006)

    # --- 6. ARMS, WHITE CUFFS & SCULPTED WHITE GLOVED HANDS ---
    for sgn in (-1, 1):
        # Upper + forearm angled slightly out
        bpy.ops.mesh.primitive_cylinder_add(vertices=18, radius=0.052, depth=0.38,
                                            location=(sgn * 0.205, -0.01, 0.89),
                                            rotation=(math.radians(4), sgn * math.radians(-11), 0))
        part(bpy.context.active_object, mat_jacket, outline=0.008)
        # Shoulder sphere
        bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=12, radius=0.058, location=(sgn * 0.175, 0, 1.06))
        part(bpy.context.active_object, mat_jacket, outline=0.006)
        # Crisp white sleeve cuff
        bpy.ops.mesh.primitive_cylinder_add(vertices=18, radius=0.056, depth=0.038,
                                            location=(sgn * 0.238, -0.022, 0.705),
                                            rotation=(math.radians(4), sgn * math.radians(-11), 0))
        part(bpy.context.active_object, mat_white, outline=0.005)
        # Expressive larger white gloved hand (palm + thumb + curled fingers matching ref!)
        hx, hy, hz = sgn * 0.255, -0.032, 0.615
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(hx, hy, hz))
        palm = bpy.context.active_object; palm.scale = (0.092, 0.068, 0.115)
        bpy.ops.object.transform_apply(scale=True)
        bp = palm.modifiers.new("Bevel", "BEVEL"); bp.width = 0.030; bp.segments = 3
        part(palm, mat_white, outline=0.009)
        # Thumb pointing inward
        bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=0.022, depth=0.065,
                                            location=(hx - sgn * 0.048, hy - 0.020, hz + 0.012),
                                            rotation=(0, sgn * math.radians(42), 0))
        part(bpy.context.active_object, mat_white, outline=0.006)
        # Curled fingers at bottom of glove
        for fi in range(3):
            bpy.ops.mesh.primitive_cylinder_add(vertices=10, radius=0.016, depth=0.055,
                                                location=(hx + sgn * (-0.018 + fi * 0.018), hy - 0.012, hz - 0.062),
                                                rotation=(math.radians(18), 0, 0))
            part(bpy.context.active_object, mat_white, outline=0.005)

    # --- 7. STICK-FIGURE BLACK LEGS IN WALKING STRIDE + BOOTS ---
    def add_stick(p0, p1, r=0.017):
        v = Vector(p1) - Vector(p0)
        bpy.ops.mesh.primitive_cylinder_add(vertices=14, radius=r, depth=v.length, location=Vector(p0) + v * 0.5)
        o = bpy.context.active_object
        o.rotation_euler = v.to_track_quat("Z", "Y").to_euler()
        part(o, mat_leg, outline=0.004)

    # Screen-left leg stepped back & slightly bent
    add_stick((-0.075, 0.0, 0.50), (-0.095, 0.06, 0.31))
    add_stick((-0.095, 0.06, 0.31), (-0.075, 0.16, 0.14))
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(-0.075, 0.13, 0.11))
    shoe_l = bpy.context.active_object; shoe_l.scale = (0.065, 0.12, 0.055)
    part(shoe_l, mat_belt, outline=0.004)

    # Screen-right leg stepping forward/down
    add_stick((0.075, 0.0, 0.50), (0.105, -0.04, 0.25))
    add_stick((0.105, -0.04, 0.25), (0.125, -0.08, 0.03))
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.125, -0.11, 0.025))
    shoe_r = bpy.context.active_object; shoe_r.scale = (0.068, 0.13, 0.052)
    part(shoe_r, mat_belt, outline=0.004)

    # Place Captain in foreground left-of-center (matching ref_captain.png!)
    root.location = (-0.30, 0.18, -0.05)
    root.scale = (0.89, 0.89, 0.89)
    root.rotation_euler = (0, 0, math.radians(6.0))
    return root


def build_scene():
    clear_scene()
    scene = bpy.context.scene
    col = scene.collection

    # Cycles CPU + AgX + DOF
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = 64
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = 0.02
    scene.cycles.use_denoising = True
    scene.cycles.denoiser = "OPENIMAGEDENOISE"
    scene.cycles.max_bounces = 6
    scene.cycles.diffuse_bounces = 3
    scene.cycles.glossy_bounces = 3
    scene.cycles.transparent_max_bounces = 12
    scene.render.use_motion_blur = True
    scene.render.motion_blur_shutter = 0.40
    scene.frame_set(1)
    scene.render.resolution_x = 540
    scene.render.resolution_y = 960
    scene.render.image_settings.file_format = "PNG"
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Medium High Contrast"
    scene.view_settings.exposure = 0.05

    # --- WORLD: Overcast cloudy steel-blue HDRI ---
    world = bpy.data.worlds.new("AirfieldWorldV2")
    scene.world = world; world.use_nodes = True
    wnt = world.node_tree; wnt.nodes.clear()
    wout = wnt.nodes.new("ShaderNodeOutputWorld")
    wbg = wnt.nodes.new("ShaderNodeBackground"); wbg.inputs["Strength"].default_value = 0.95
    tc = wnt.nodes.new("ShaderNodeTexCoord")
    mp = wnt.nodes.new("ShaderNodeMapping")
    mp.inputs["Rotation"].default_value = (0, 0, math.radians(115))
    wenv = wnt.nodes.new("ShaderNodeTexEnvironment")
    wenv.image = bpy.data.images.load(HDRI, check_existing=True)
    # Dramatic puffy blue-gray overcast clouds blended with HDRI for camera rays!
    lp_w = wnt.nodes.new("ShaderNodeLightPath")
    noise_c = wnt.nodes.new("ShaderNodeTexNoise")
    noise_c.inputs["Scale"].default_value = 7.8
    noise_c.inputs["Detail"].default_value = 9.0
    noise_c.inputs["Roughness"].default_value = 0.60
    noise_c.inputs["Distortion"].default_value = 0.12
    cr = wnt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].position = 0.40
    cr.color_ramp.elements[0].color = (0.19, 0.33, 0.50, 1.0)  # steel-blue overcast sky gap (#7899bc)
    cr.color_ramp.elements[1].position = 0.64
    cr.color_ramp.elements[1].color = (0.62, 0.73, 0.84, 1.0)  # puffy bright overcast cloud (#b8cde0)
    wbg_cam = wnt.nodes.new("ShaderNodeBackground"); wbg_cam.inputs["Strength"].default_value = 0.96
    wmix = wnt.nodes.new("ShaderNodeMixShader")
    wnt.links.new(tc.outputs["Generated"], mp.inputs["Vector"])
    wnt.links.new(mp.outputs["Vector"], wenv.inputs["Vector"])
    wnt.links.new(mp.outputs["Vector"], noise_c.inputs["Vector"])
    wnt.links.new(noise_c.outputs["Fac"], cr.inputs["Fac"])
    wnt.links.new(wenv.outputs["Color"], wbg.inputs["Color"])
    wnt.links.new(cr.outputs["Color"], wbg_cam.inputs["Color"])
    wnt.links.new(lp_w.outputs["Is Camera Ray"], wmix.inputs["Fac"])
    wnt.links.new(wbg.outputs["Background"], wmix.inputs[1])
    wnt.links.new(wbg_cam.outputs["Background"], wmix.inputs[2])
    wnt.links.new(wmix.outputs["Shader"], wout.inputs["Surface"])

    # Soft overcast directional Sun (high cool-white diffuse key)
    bpy.ops.object.light_add(type="SUN", location=(0, 0, 10), rotation=(math.radians(48), math.radians(-18), math.radians(28)))
    sun = bpy.context.active_object
    sun.data.energy = 2.65
    sun.data.angle = math.radians(16.0)
    sun.data.color = (0.96, 0.97, 1.0)

    # --- 1. PHOTOREAL MUDDY AIRFIELD GROUND ---
    mat_mud = make_mud_material()
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=48, y_subdivisions=48, size=60.0, location=(0, 14, 0))
    ground = bpy.context.active_object
    # Subtle natural rut undulations
    rng_g = random.Random(5)
    for v in ground.data.vertices:
        d_cap = math.hypot(v.co.x + 0.24, v.co.y + 14.0)
        if d_cap > 0.6:
            v.co.z = 0.03 * math.sin(v.co.x * 0.9) * math.cos(v.co.y * 0.7) + rng_g.uniform(-0.015, 0.015)
    set_smooth(ground)
    ground.data.materials.append(mat_mud)

    # --- 2. DISTANT REALISTIC CONIFER PINE FOREST (alpha branch cards!) ---
    mat_bark = make_pbr("Mat_Bark", (0.06, 0.05, 0.04), roughness=0.92)
    mat_pine_card = make_pine_card_material()
    tree_specs = [
        # Lush dense left spruce forest + mid treetops behind fuselage!
        (-6.6, 11.8, 5.5), (-5.4, 11.2, 6.1), (-4.3, 12.0, 5.6),
        (-3.2, 11.5, 6.0), (-2.1, 12.4, 5.3), (-1.1, 12.8, 5.1),
        ( 0.0, 13.6, 4.9), ( 1.1, 14.2, 4.7), ( 2.2, 14.8, 4.3),
        (-5.8, 14.8, 6.5), (-4.6, 15.2, 6.2), (-3.0, 15.5, 6.0),
        (-1.4, 15.8, 5.8), ( 0.6, 16.2, 5.5), ( 5.8, 14.0, 5.0),
    ]
    for idx, (tx, ty, th) in enumerate(tree_specs):
        build_conifer_tree((tx, ty, 0.0), th, 100 + idx, mat_bark, mat_pine_card)

    # --- 3. MILITARY CANVAS RIDGE TENT (left background behind wing!) ---
    mat_tent = make_pbr("Mat_CanvasTent", (0.14, 0.19, 0.21), roughness=0.90, bump_scale=35.0, bump_strength=0.12)
    bm = bmesh.new()
    # Pitched military A-frame tent with ridge and slight wall slope
    w, l, h_wall, h_peak = 1.15, 2.2, 0.65, 1.55
    pts = [
        (-w, -l/2, 0), (w, -l/2, 0), (w*0.92, -l/2, h_wall), (0, -l/2, h_peak), (-w*0.92, -l/2, h_wall),
        (-w,  l/2, 0), (w,  l/2, 0), (w*0.92,  l/2, h_wall), (0,  l/2, h_peak), (-w*0.92,  l/2, h_wall),
    ]
    vs = [bm.verts.new(p) for p in pts]
    bm.faces.new((vs[0], vs[5], vs[9], vs[4]))
    bm.faces.new((vs[4], vs[9], vs[8], vs[3]))
    bm.faces.new((vs[3], vs[8], vs[7], vs[2]))
    bm.faces.new((vs[2], vs[7], vs[6], vs[1]))
    bm.faces.new((vs[0], vs[1], vs[2], vs[3], vs[4]))
    bm.faces.new((vs[5], vs[9], vs[8], vs[7], vs[6]))
    tmesh = bpy.data.meshes.new("MilTent")
    bm.to_mesh(tmesh); bm.free()
    tobj = bpy.data.objects.new("MilTent", tmesh)
    tobj.location = (-2.05, 8.8, 0.0)
    tobj.scale = (1.15, 1.15, 1.15)
    tobj.rotation_euler = (0, 0, math.radians(22))
    tobj.data.materials.append(mat_tent)
    col.objects.link(tobj)

    # --- 4. 3 POLY HAVEN CC0 OIL DRUMS (right background!) ---
    mat_drum_dark = make_pbr("Mat_DrumDark", (0.09, 0.11, 0.13), roughness=0.52, metallic=0.65, bump_scale=28.0, bump_strength=0.10)
    if os.path.exists(BARREL_GLTF):
        for bi, bx in enumerate([2.35, 2.88, 3.40]):
            before = set(bpy.data.objects)
            bpy.ops.import_scene.gltf(filepath=BARREL_GLTF)
            imported = [o for o in bpy.data.objects if o not in before]
            for o in imported:
                if o.type == "MESH":
                    o.data.materials.clear()
                    o.data.materials.append(mat_drum_dark)
                if o.parent is None:
                    o.location = (bx, 9.8, 0.0)
                    o.scale = (0.72, 0.72, 0.72)
                    o.rotation_euler = (0, 0, math.radians(bi * 55))

    # --- 5. FINITE AERIAL HAZE VOLUME (Rule 4: finite box behind plane only!) ---
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0, 16.0, 2.2))
    hbox = bpy.context.active_object
    hbox.scale = (36.0, 14.0, 4.4)
    mat_haze = bpy.data.materials.new("Mat_AerialHaze")
    mat_haze.use_nodes = True
    hnt = mat_haze.node_tree; hnt.nodes.clear()
    hout = hnt.nodes.new("ShaderNodeOutputMaterial")
    vs = hnt.nodes.new("ShaderNodeVolumeScatter")
    vs.inputs["Color"].default_value = (0.62, 0.76, 0.88, 1.0)
    vs.inputs["Density"].default_value = 0.0032
    vs.inputs["Anisotropy"].default_value = 0.35
    hnt.links.new(vs.outputs["Volume"], hout.inputs["Volume"])
    hbox.data.materials.append(mat_haze)

    # --- 6. HERO P-51 MUSTANG & HERO CAPTAIN ---
    build_p51_mustang()
    build_captain()

    # --- 7. CAMERA + REAL SHALLOW DOF ---
    bpy.ops.object.camera_add(location=(0.06, -3.55, 1.06))
    cam = bpy.context.active_object
    cam.data.lens = 33.0
    cam.data.sensor_width = 36.0
    cam.data.dof.use_dof = True
    cam.data.dof.focus_distance = 3.55
    cam.data.dof.aperture_fstop = 2.4
    target = Vector((0.12, 0.8, 1.12))
    cam.rotation_euler = (target - cam.location).to_track_quat("-Z", "Y").to_euler()
    scene.camera = cam

    # --- 8. COMPOSITOR GRADE (LOOKDEV.md cool steel-blue war-film grade) ---
    scene.use_nodes = True
    cnt = scene.node_tree; cnt.nodes.clear()
    rl = cnt.nodes.new("CompositorNodeRLayers")
    cb = cnt.nodes.new("CompositorNodeColorBalance")
    cb.correction_method = "LIFT_GAMMA_GAIN"
    cb.lift = (0.97, 1.00, 1.045)
    cb.gamma = (0.97, 0.995, 1.03)
    cb.gain = (0.95, 1.00, 1.05)
    hsv_c = cnt.nodes.new("CompositorNodeHueSat")
    hsv_c.inputs["Saturation"].default_value = 0.78
    glare = cnt.nodes.new("CompositorNodeGlare")
    glare.glare_type = "FOG_GLOW"
    glare.threshold = 0.85
    glare.mix = -0.75
    glare.size = 7
    comp = cnt.nodes.new("CompositorNodeComposite")
    cnt.links.new(rl.outputs["Image"], glare.inputs["Image"])
    cnt.links.new(glare.outputs["Image"], cb.inputs["Image"])
    cnt.links.new(cb.outputs["Image"], hsv_c.inputs["Image"])
    cnt.links.new(hsv_c.outputs["Image"], comp.inputs["Image"])

    os.makedirs(os.path.dirname(OUT_PATH), exist_ok=True)
    scene.render.filepath = OUT_PATH
    t0 = time.time()
    bpy.ops.render.render(write_still=True)
    print(f"RENDERED {OUT_PATH} in {time.time() - t0:.1f}s")


if __name__ == "__main__":
    build_scene()
