"""1:1 Frame Match V3 — CAPTAIN (ref_captain.png, PulpSnip RmxkjitYDWY) in Blender 5.3.1.
Uses:
- MIT P-51D Mustang GLB (angels_mustang.glb) + custom high-detail landing gear, gun barrels, riveted panel/wear PBR
- Poly Haven CC0 3D fir trees (fir_sapling_medium), 3D grass (grass_medium_01), barrels (barrel_03), mud_forest/brown_mud_03/aerial_grass_rock PBR, belfast_open_field overcast HDRI
- Real Blender 5.3 Cloth Simulation + Wind Force Field on silk scarf + displaced sleeve wrinkles
- Blender 5.3 Grease Pencil Line Art restricted strictly to Character collection (contour + crease + intersection)
- Centered rotational motion blur (frame 23->25 rendered at frame 24) + Blender 5.3 CompositorNodeTree grade
"""
import math, os, random, sys, time
import bpy
import bmesh
from mathutils import Vector, Euler

OUT_PATH = sys.argv[-1] if sys.argv[-1].endswith(".png") else "/workspace/engine-research/clone/renders/frame_match_v3/captain_iter1.png"
ROOT_DIR = os.environ.get("RENDER_ROOT", "/workspace/engine-research/clone")
ASSETS_V2 = f"{ROOT_DIR}/assets_v2"
ASSETS_V3 = f"{ROOT_DIR}/assets_v3"
HERO_FRAME = 24


def setup_cycles_device(scene):
    """Prefer Cycles HIP on the AMD Radeon RX 6550M; fall back to CPU. V4_DEVICE=CPU forces CPU."""
    want = os.environ.get("V4_DEVICE", "HIP").upper()
    if want == "HIP":
        try:
            prefs = bpy.context.preferences.addons["cycles"].preferences
            prefs.compute_device_type = "HIP"
            prefs.get_devices()
            gpus = [d for d in prefs.devices if d.type == "HIP"]
            if gpus:
                for d in prefs.devices:
                    # discrete card only; skip integrated Radeon to save the 4 GB budget
                    d.use = (d.type == "HIP" and "6550" in d.name) or False
                if not any(d.use for d in gpus):
                    for d in gpus:
                        d.use = True
                scene.cycles.device = "GPU"
                try:
                    scene.cycles.denoiser = "OPENIMAGEDENOISE"
                except Exception:
                    pass
                return "HIP:" + ",".join(d.name for d in prefs.devices if d.use)
        except Exception as e:
            print("HIP setup failed:", e)
    scene.cycles.device = "CPU"
    return "CPU"


def add_fabric_weave(mat, weave_scale=900.0, weave_strength=0.55, wrinkle_scale=14.0, wrinkle_strength=0.35, fuzz=0.35):
    """Woven cloth: crossed warp/weft threads (wave bands) + fine noise, plus low-frequency wrinkle bump and sheen fuzz."""
    nt = mat.node_tree
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    # thread grid: two perpendicular wave bands multiplied
    wv1 = nt.nodes.new("ShaderNodeTexWave")
    wv1.wave_type = "BANDS"; wv1.bands_direction = "X"; wv1.wave_profile = "SIN"
    wv1.inputs["Scale"].default_value = weave_scale
    wv1.inputs["Distortion"].default_value = 1.5
    wv1.inputs["Detail"].default_value = 2.0
    wv2 = nt.nodes.new("ShaderNodeTexWave")
    wv2.wave_type = "BANDS"; wv2.bands_direction = "Y"; wv2.wave_profile = "SIN"
    wv2.inputs["Scale"].default_value = weave_scale
    wv2.inputs["Distortion"].default_value = 1.5
    wv2.inputs["Detail"].default_value = 2.0
    nt.links.new(tc.outputs["Object"], wv1.inputs["Vector"])
    nt.links.new(tc.outputs["Object"], wv2.inputs["Vector"])
    mul = nt.nodes.new("ShaderNodeMath"); mul.operation = "MULTIPLY"
    nt.links.new(wv1.outputs["Fac"], mul.inputs[0])
    nt.links.new(wv2.outputs["Fac"], mul.inputs[1])
    fine = nt.nodes.new("ShaderNodeTexNoise")
    fine.inputs["Scale"].default_value = weave_scale * 1.7
    fine.inputs["Detail"].default_value = 4.0
    nt.links.new(tc.outputs["Object"], fine.inputs["Vector"])
    mixf = nt.nodes.new("ShaderNodeMath"); mixf.operation = "MULTIPLY_ADD"
    mixf.inputs[1].default_value = 0.35
    nt.links.new(fine.outputs["Fac"], mixf.inputs[0])
    nt.links.new(mul.outputs["Value"], mixf.inputs[2])
    # wrinkles
    wr = nt.nodes.new("ShaderNodeTexNoise")
    wr.inputs["Scale"].default_value = wrinkle_scale
    wr.inputs["Detail"].default_value = 5.0
    wr.inputs["Roughness"].default_value = 0.6
    nt.links.new(tc.outputs["Object"], wr.inputs["Vector"])
    # stretch wrinkles vertically along the body (cloth folds run around the torso)
    mpw = nt.nodes.new("ShaderNodeMapping")
    mpw.inputs["Scale"].default_value = (1.0, 1.0, 0.35)
    nt.links.new(tc.outputs["Object"], mpw.inputs["Vector"])
    nt.links.new(mpw.outputs["Vector"], wr.inputs["Vector"])
    b1 = nt.nodes.new("ShaderNodeBump")
    b1.inputs["Strength"].default_value = wrinkle_strength
    b1.inputs["Distance"].default_value = 0.02
    nt.links.new(wr.outputs["Fac"], b1.inputs["Height"])
    b2 = nt.nodes.new("ShaderNodeBump")
    b2.inputs["Strength"].default_value = weave_strength
    b2.inputs["Distance"].default_value = 0.0012
    nt.links.new(mixf.outputs["Value"], b2.inputs["Height"])
    nt.links.new(b1.outputs["Normal"], b2.inputs["Normal"])
    nt.links.new(b2.outputs["Normal"], bsdf.inputs["Normal"])
    # subtle thread colour variation so the weave reads in the albedo too
    base = bsdf.inputs["Base Color"].default_value[:]
    mixc = nt.nodes.new("ShaderNodeMix")
    mixc.data_type = "RGBA"
    mixc.blend_type = "MULTIPLY"
    mixc.inputs["Factor"].default_value = 0.38
    mixc.inputs["A"].default_value = base
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (0.62, 0.62, 0.66, 1.0)
    ramp.color_ramp.elements[1].color = (1.18, 1.18, 1.18, 1.0)
    nt.links.new(mixf.outputs["Value"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], mixc.inputs["B"])
    nt.links.new(mixc.outputs["Result"], bsdf.inputs["Base Color"])
    # fuzzy cloth shading
    bsdf.inputs["Sheen Weight"].default_value = max(bsdf.inputs["Sheen Weight"].default_value, fuzz)
    bsdf.inputs["Sheen Roughness"].default_value = 0.35
    bsdf.inputs["Roughness"].default_value = 0.82
    bsdf.inputs["Specular IOR Level"].default_value = 0.25
    return mat


def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def set_smooth(obj):
    if obj.type == "MESH" and obj.data:
        for p in obj.data.polygons:
            p.use_smooth = True


def link_to_col(obj, col):
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    col.objects.link(obj)


def add_backface_outline(obj, thickness=0.011, color=(0.003, 0.006, 0.014), mat_name="Mat_InkOutline"):
    mat = bpy.data.materials.get(mat_name)
    if mat is None:
        mat = bpy.data.materials.new(mat_name)
        mat.use_nodes = True
        nt = mat.node_tree
        nt.nodes.clear()
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        lp = nt.nodes.new("ShaderNodeLightPath")
        geom = nt.nodes.new("ShaderNodeNewGeometry")
        inv_bf = nt.nodes.new("ShaderNodeMath")
        inv_bf.operation = "SUBTRACT"
        inv_bf.inputs[0].default_value = 1.0
        nt.links.new(geom.outputs["Backfacing"], inv_bf.inputs[1])
        # Show ink ONLY for Camera Rays hitting the back-rim (Backfacing == 0) of the flipped-normal hull!
        # All Shadow/Diffuse/Glossy/AO rays see pure TransparentBSDF -> character is 100% lit!
        show_ink = nt.nodes.new("ShaderNodeMath")
        show_ink.operation = "MULTIPLY"
        nt.links.new(lp.outputs["Is Camera Ray"], show_ink.inputs[0])
        nt.links.new(inv_bf.outputs["Value"], show_ink.inputs[1])
        trans = nt.nodes.new("ShaderNodeBsdfTransparent")
        em = nt.nodes.new("ShaderNodeEmission")
        em.inputs["Color"].default_value = (*color, 1.0)
        em.inputs["Strength"].default_value = 1.0
        mix = nt.nodes.new("ShaderNodeMixShader")
        nt.links.new(show_ink.outputs["Value"], mix.inputs["Fac"])
        nt.links.new(trans.outputs["BSDF"], mix.inputs[1])
        nt.links.new(em.outputs["Emission"], mix.inputs[2])
        nt.links.new(mix.outputs["Shader"], out.inputs["Surface"])
    if len(obj.data.materials) == 0:
        obj.data.materials.append(bpy.data.materials.new("TmpBase"))
    idx = len(obj.data.materials)
    obj.data.materials.append(mat)
    mod = obj.modifiers.new("InkOutline", "SOLIDIFY")
    mod.thickness = thickness * float(os.environ.get("V4_OUTLINE", "3.8"))
    mod.offset = 1.0
    mod.use_flip_normals = True
    mod.material_offset = idx
    mod.use_rim = False
    return mod

def make_pbr(name, color, roughness=0.5, metallic=0.0, bump_scale=25.0, bump_strength=0.0, coat=0.0, sheen=0.0):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    if coat > 0:
        bsdf.inputs["Coat Weight"].default_value = coat
    if sheen > 0:
        bsdf.inputs["Sheen Weight"].default_value = sheen
    if bump_strength > 0:
        tc = nt.nodes.new("ShaderNodeTexCoord")
        ns = nt.nodes.new("ShaderNodeTexNoise")
        ns.inputs["Scale"].default_value = bump_scale
        ns.inputs["Detail"].default_value = 6.0
        bp = nt.nodes.new("ShaderNodeBump")
        bp.inputs["Strength"].default_value = bump_strength
        bp.inputs["Distance"].default_value = 0.015
        nt.links.new(tc.outputs["Object"], ns.inputs["Vector"])
        nt.links.new(ns.outputs["Fac"], bp.inputs["Height"])
        nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def make_ground_material():
    """Photoreal muddy brown airfield transitioning to grassy mud in midground (Poly Haven CC0)."""
    mat = bpy.data.materials.new("Mat_AirfieldMudV3")
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Specular IOR Level"].default_value = 0.35

    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (14.0, 14.0, 1.0)
    nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])

    # Mud Diffuse (Poly Haven mud_forest)
    tex_d = nt.nodes.new("ShaderNodeTexImage")
    tex_d.image = bpy.data.images.load(f"{ASSETS_V3}/textures/mud_forest/Diffuse.jpg", check_existing=True)
    nt.links.new(mp.outputs["Vector"], tex_d.inputs["Vector"])

    # Darken & warm-earth tint to match ref_captain dark earthy mud
    hsv = nt.nodes.new("ShaderNodeHueSaturation")
    hsv.inputs["Saturation"].default_value = 0.65
    hsv.inputs["Value"].default_value = 1.45
    nt.links.new(tex_d.outputs["Color"], hsv.inputs["Color"])

    # AO multiply for deep muddy crevices
    tex_ao = nt.nodes.new("ShaderNodeTexImage")
    tex_ao.image = bpy.data.images.load(f"{ASSETS_V3}/textures/mud_forest/AO.jpg", check_existing=True)
    tex_ao.image.colorspace_settings.name = "Non-Color"
    nt.links.new(mp.outputs["Vector"], tex_ao.inputs["Vector"])

    mix_ao = nt.nodes.new("ShaderNodeMix")
    mix_ao.data_type = "RGBA"
    mix_ao.blend_type = "MULTIPLY"
    mix_ao.inputs["Factor"].default_value = 0.75
    nt.links.new(hsv.outputs["Color"], mix_ao.inputs["A"])
    nt.links.new(tex_ao.outputs["Color"], mix_ao.inputs["B"])

    # Midground grass blend (Y > 2.5m) using Poly Haven aerial_grass_rock
    mp_g = nt.nodes.new("ShaderNodeMapping")
    mp_g.inputs["Scale"].default_value = (10.0, 10.0, 1.0)
    nt.links.new(tc.outputs["UV"], mp_g.inputs["Vector"])
    tex_gd = nt.nodes.new("ShaderNodeTexImage")
    tex_gd.image = bpy.data.images.load(f"{ASSETS_V3}/textures/aerial_grass_rock/Diffuse.jpg", check_existing=True)
    nt.links.new(mp_g.outputs["Vector"], tex_gd.inputs["Vector"])
    hsv_g = nt.nodes.new("ShaderNodeHueSaturation")
    hsv_g.inputs["Saturation"].default_value = 0.78
    hsv_g.inputs["Value"].default_value = 0.55
    nt.links.new(tex_gd.outputs["Color"], hsv_g.inputs["Color"])

    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], sep.inputs["Vector"])
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value = 2.6
    mr.inputs["From Max"].default_value = 6.5
    mr.clamp = True
    nt.links.new(sep.outputs["Y"], mr.inputs["Value"])

    gnoise = nt.nodes.new("ShaderNodeTexNoise")
    gnoise.inputs["Scale"].default_value = 0.9
    gnoise.inputs["Detail"].default_value = 5.0
    nt.links.new(tc.outputs["Object"], gnoise.inputs["Vector"])
    gmul = nt.nodes.new("ShaderNodeMath")
    gmul.operation = "MULTIPLY"
    nt.links.new(mr.outputs["Result"], gmul.inputs[0])
    nt.links.new(gnoise.outputs["Fac"], gmul.inputs[1])

    mix_grass = nt.nodes.new("ShaderNodeMix")
    mix_grass.data_type = "RGBA"
    nt.links.new(gmul.outputs["Value"], mix_grass.inputs["Factor"])
    nt.links.new(mix_ao.outputs["Result"], mix_grass.inputs["A"])
    nt.links.new(hsv_g.outputs["Color"], mix_grass.inputs["B"])
    nt.links.new(mix_grass.outputs["Result"], bsdf.inputs["Base Color"])

    # Matte-damp roughness (0.52..0.88) so ground stays earthy brown instead of sky-blue mirror!
    tex_r = nt.nodes.new("ShaderNodeTexImage")
    tex_r.image = bpy.data.images.load(f"{ASSETS_V3}/textures/mud_forest/Rough.jpg", check_existing=True)
    tex_r.image.colorspace_settings.name = "Non-Color"
    nt.links.new(mp.outputs["Vector"], tex_r.inputs["Vector"])
    rmap = nt.nodes.new("ShaderNodeMapRange")
    rmap.inputs["From Min"].default_value = 0.15
    rmap.inputs["From Max"].default_value = 0.95
    rmap.inputs["To Min"].default_value = 0.50
    rmap.inputs["To Max"].default_value = 0.88
    rmap.clamp = True
    nt.links.new(tex_r.outputs["Color"], rmap.inputs["Value"])
    nt.links.new(rmap.outputs["Result"], bsdf.inputs["Roughness"])

    # Normal map
    tex_n = nt.nodes.new("ShaderNodeTexImage")
    tex_n.image = bpy.data.images.load(f"{ASSETS_V3}/textures/mud_forest/nor_gl.jpg", check_existing=True)
    tex_n.image.colorspace_settings.name = "Non-Color"
    nt.links.new(mp.outputs["Vector"], tex_n.inputs["Vector"])
    nmap = nt.nodes.new("ShaderNodeNormalMap")
    nmap.inputs["Strength"].default_value = 1.4
    nt.links.new(tex_n.outputs["Color"], nmap.inputs["Color"])
    nt.links.new(nmap.outputs["Normal"], bsdf.inputs["Normal"])

    # Micro-displacement
    tex_disp = nt.nodes.new("ShaderNodeTexImage")
    tex_disp.image = bpy.data.images.load(f"{ASSETS_V3}/textures/mud_forest/Displacement.jpg", check_existing=True)
    tex_disp.image.colorspace_settings.name = "Non-Color"
    nt.links.new(mp.outputs["Vector"], tex_disp.inputs["Vector"])
    disp = nt.nodes.new("ShaderNodeDisplacement")
    disp.inputs["Scale"].default_value = 0.08
    disp.inputs["Midlevel"].default_value = 0.5
    nt.links.new(tex_disp.outputs["Color"], disp.inputs["Height"])
    nt.links.new(disp.outputs["Displacement"], out.inputs["Displacement"])

    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def make_p51_blue_material():
    """Weathered WWII navy blue aircraft fuselage with panel lines, rivets, AO grime, and chipped silver edges."""
    mat = bpy.data.materials.new("Mat_P51_NavyV3")
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")

    tc = nt.nodes.new("ShaderNodeTexCoord")
    # Box-projected Object coords for crisp rivets/panel seams across the imported GLB
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (0.55, 0.55, 0.55)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])

    # Rivet & panel line bump texture (box projection)
    tex_riv = nt.nodes.new("ShaderNodeTexImage")
    tex_riv.image = bpy.data.images.load(f"{ASSETS_V3}/generated/p51_rivet_bump.png", check_existing=True)
    tex_riv.image.colorspace_settings.name = "Non-Color"
    tex_riv.projection = "BOX"
    tex_riv.projection_blend = 0.15
    nt.links.new(mp.outputs["Vector"], tex_riv.inputs["Vector"])

    # Chipped paint wear mask
    tex_wear = nt.nodes.new("ShaderNodeTexImage")
    tex_wear.image = bpy.data.images.load(f"{ASSETS_V3}/generated/p51_wear_mask.png", check_existing=True)
    tex_wear.image.colorspace_settings.name = "Non-Color"
    tex_wear.projection = "BOX"
    tex_wear.projection_blend = 0.15
    nt.links.new(mp.outputs["Vector"], tex_wear.inputs["Vector"])

    # White cowling bands near Y in [3.25..3.85] (local nose coordinates of angels_mustang)
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], sep.inputs["Vector"])

    # Band 1: Y in [3.35, 3.47], Band 2: Y in [3.58, 3.70]
    cr_band = nt.nodes.new("ShaderNodeValToRGB")
    cr_band.color_ramp.interpolation = "CONSTANT"
    elems = cr_band.color_ramp.elements
    elems[0].position = 0.0; elems[0].color = (0, 0, 0, 1)
    elems[1].position = 0.30; elems[1].color = (1, 1, 1, 1)
    e2 = cr_band.color_ramp.elements.new(0.46); e2.color = (0, 0, 0, 1)
    e3 = cr_band.color_ramp.elements.new(0.62); e3.color = (1, 1, 1, 1)
    e4 = cr_band.color_ramp.elements.new(0.78); e4.color = (0, 0, 0, 1)

    mr_y = nt.nodes.new("ShaderNodeMapRange")
    mr_y.inputs["From Min"].default_value = 3.05
    mr_y.inputs["From Max"].default_value = 3.85
    mr_y.clamp = True
    nt.links.new(sep.outputs["Y"], mr_y.inputs["Value"])
    nt.links.new(mr_y.outputs["Result"], cr_band.inputs["Fac"])

    # Grunge noise + Ambient Occlusion grime
    ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
    ao.inputs["Distance"].default_value = 0.45
    gnoise = nt.nodes.new("ShaderNodeTexNoise")
    gnoise.inputs["Scale"].default_value = 3.5
    gnoise.inputs["Detail"].default_value = 8.0
    gnoise.inputs["Roughness"].default_value = 0.65
    nt.links.new(tc.outputs["Object"], gnoise.inputs["Vector"])

    # Base deep WWII navy paint mixed with grime
    mix_navy = nt.nodes.new("ShaderNodeMix")
    mix_navy.data_type = "RGBA"
    mix_navy.inputs["A"].default_value = (0.012, 0.040, 0.150, 1.0)
    mix_navy.inputs["B"].default_value = (0.030, 0.085, 0.260, 1.0)
    nt.links.new(gnoise.outputs["Fac"], mix_navy.inputs["Factor"])

    # Mix white cowling stripes
    mix_stripe = nt.nodes.new("ShaderNodeMix")
    mix_stripe.data_type = "RGBA"
    mix_stripe.inputs["B"].default_value = (0.78, 0.81, 0.86, 1.0)
    nt.links.new(cr_band.outputs["Color"], mix_stripe.inputs["Factor"])
    nt.links.new(mix_navy.outputs["Result"], mix_stripe.inputs["A"])

    # Mix silver chipped edge wear on top
    wmul = nt.nodes.new("ShaderNodeMath")
    wmul.operation = "MULTIPLY"
    wmul.inputs[1].default_value = 0.55
    nt.links.new(tex_wear.outputs["Color"], wmul.inputs[0])

    mix_chip = nt.nodes.new("ShaderNodeMix")
    mix_chip.data_type = "RGBA"
    mix_chip.inputs["B"].default_value = (0.58, 0.62, 0.68, 1.0)
    nt.links.new(wmul.outputs["Value"], mix_chip.inputs["Factor"])
    nt.links.new(mix_stripe.outputs["Result"], mix_chip.inputs["A"])

    # Multiply AO for deep panel/crevice darkening
    mix_ao = nt.nodes.new("ShaderNodeMix")
    mix_ao.data_type = "RGBA"
    mix_ao.blend_type = "MULTIPLY"
    mix_ao.inputs["Factor"].default_value = 0.65
    nt.links.new(mix_chip.outputs["Result"], mix_ao.inputs["A"])
    nt.links.new(ao.outputs["Color"], mix_ao.inputs["B"])
    nt.links.new(mix_ao.outputs["Result"], bsdf.inputs["Base Color"])

    # Metallic & Roughness variance (painted metal + bare chipped aluminum)
    m_map = nt.nodes.new("ShaderNodeMapRange")
    m_map.inputs["From Min"].default_value = 0.0
    m_map.inputs["From Max"].default_value = 1.0
    m_map.inputs["To Min"].default_value = 0.55
    m_map.inputs["To Max"].default_value = 0.96
    nt.links.new(wmul.outputs["Value"], m_map.inputs["Value"])
    nt.links.new(m_map.outputs["Result"], bsdf.inputs["Metallic"])

    r_map = nt.nodes.new("ShaderNodeMapRange")
    r_map.inputs["From Min"].default_value = 0.2
    r_map.inputs["From Max"].default_value = 0.8
    r_map.inputs["To Min"].default_value = 0.24
    r_map.inputs["To Max"].default_value = 0.46
    r_map.clamp = True
    nt.links.new(gnoise.outputs["Fac"], r_map.inputs["Value"])
    nt.links.new(r_map.outputs["Result"], bsdf.inputs["Roughness"])
    bsdf.inputs["Coat Weight"].default_value = 0.35
    bsdf.inputs["Coat Roughness"].default_value = 0.22

    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.32
    bp.inputs["Distance"].default_value = 0.008
    nt.links.new(tex_riv.outputs["Color"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])

    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def make_weathered_aluminum_material():
    """Weathered bare riveted WWII aluminum for wings, landing gear struts, and spinner tip."""
    mat = bpy.data.materials.new("Mat_P51_AluminumV3")
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")

    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (0.45, 0.45, 0.45)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])

    tex_riv = nt.nodes.new("ShaderNodeTexImage")
    tex_riv.image = bpy.data.images.load(f"{ASSETS_V3}/generated/p51_rivet_bump.png", check_existing=True)
    tex_riv.image.colorspace_settings.name = "Non-Color"
    tex_riv.projection = "BOX"
    tex_riv.projection_blend = 0.15
    nt.links.new(mp.outputs["Vector"], tex_riv.inputs["Vector"])

    gnoise = nt.nodes.new("ShaderNodeTexNoise")
    gnoise.inputs["Scale"].default_value = 2.8
    gnoise.inputs["Detail"].default_value = 7.0
    nt.links.new(tc.outputs["Object"], gnoise.inputs["Vector"])

    ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
    ao.inputs["Distance"].default_value = 0.4

    mix_col = nt.nodes.new("ShaderNodeMix")
    mix_col.data_type = "RGBA"
    mix_col.inputs["A"].default_value = (0.42, 0.46, 0.52, 1.0)
    mix_col.inputs["B"].default_value = (0.68, 0.72, 0.77, 1.0)
    nt.links.new(gnoise.outputs["Fac"], mix_col.inputs["Factor"])

    mix_ao = nt.nodes.new("ShaderNodeMix")
    mix_ao.data_type = "RGBA"
    mix_ao.blend_type = "MULTIPLY"
    mix_ao.inputs["Factor"].default_value = 0.55
    nt.links.new(mix_col.outputs["Result"], mix_ao.inputs["A"])
    nt.links.new(ao.outputs["Color"], mix_ao.inputs["B"])
    nt.links.new(mix_ao.outputs["Result"], bsdf.inputs["Base Color"])

    bsdf.inputs["Metallic"].default_value = 0.92
    r_map = nt.nodes.new("ShaderNodeMapRange")
    r_map.inputs["From Min"].default_value = 0.25
    r_map.inputs["From Max"].default_value = 0.75
    r_map.inputs["To Min"].default_value = 0.16
    r_map.inputs["To Max"].default_value = 0.36
    r_map.clamp = True
    nt.links.new(gnoise.outputs["Fac"], r_map.inputs["Value"])
    nt.links.new(r_map.outputs["Result"], bsdf.inputs["Roughness"])

    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.28
    bp.inputs["Distance"].default_value = 0.008
    nt.links.new(tex_riv.outputs["Color"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])

    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def make_prop_blade_material():
    """Dark weathered metal propeller blade with shader-driven white tip band & chipped leading edge (Rule 26)."""
    mat = bpy.data.materials.new("Mat_PropBladeV3")
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")

    tc = nt.nodes.new("ShaderNodeTexCoord")
    # Radial distance in X-Z plane from propeller axis (Y) -> crisp white tip stripe on all 4 blades!
    sep_b = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], sep_b.inputs["Vector"])
    comb_xz = nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(sep_b.outputs["X"], comb_xz.inputs["X"])
    nt.links.new(sep_b.outputs["Z"], comb_xz.inputs["Z"])
    vec_math = nt.nodes.new("ShaderNodeVectorMath")
    vec_math.operation = "LENGTH"
    nt.links.new(comb_xz.outputs["Vector"], vec_math.inputs[0])

    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value = 1.32
    mr.inputs["From Max"].default_value = 1.62
    mr.clamp = True
    nt.links.new(vec_math.outputs["Value"], mr.inputs["Value"])

    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.interpolation = "CONSTANT"
    cr.color_ramp.elements[0].position = 0.0; cr.color_ramp.elements[0].color = (0, 0, 0, 1)
    cr.color_ramp.elements[1].position = 0.35; cr.color_ramp.elements[1].color = (1, 1, 1, 1)
    e2 = cr.color_ramp.elements.new(0.68); e2.color = (0, 0, 0, 1)
    nt.links.new(mr.outputs["Result"], cr.inputs["Fac"])

    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.inputs["A"].default_value = (0.025, 0.032, 0.048, 1.0)
    mix.inputs["B"].default_value = (0.86, 0.89, 0.92, 1.0)
    nt.links.new(cr.outputs["Color"], mix.inputs["Factor"])
    nt.links.new(mix.outputs["Result"], bsdf.inputs["Base Color"])

    bsdf.inputs["Metallic"].default_value = 0.65
    bsdf.inputs["Roughness"].default_value = 0.28
    bsdf.inputs["Coat Weight"].default_value = 0.25
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def make_spinner_material():
    """Navy blue spinner cone with chrome silver tip & white base ring."""
    mat = bpy.data.materials.new("Mat_SpinnerV3")
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], sep.inputs["Vector"])

    # Spinner Y goes 3.86 (base) -> 4.58 (tip)
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value = 3.86
    mr.inputs["From Max"].default_value = 4.58
    mr.clamp = True
    nt.links.new(sep.outputs["Y"], mr.inputs["Value"])

    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.interpolation = "CONSTANT"
    cr.color_ramp.elements[0].position = 0.0; cr.color_ramp.elements[0].color = (0.82, 0.85, 0.88, 1.0)
    cr.color_ramp.elements[1].position = 0.14; cr.color_ramp.elements[1].color = (0.018, 0.038, 0.098, 1.0)
    e2 = cr.color_ramp.elements.new(0.68); e2.color = (0.76, 0.80, 0.84, 1.0)
    nt.links.new(mr.outputs["Result"], cr.inputs["Fac"])
    nt.links.new(cr.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Metallic"].default_value = 0.88
    bsdf.inputs["Roughness"].default_value = 0.18
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def make_tire_material():
    mat = bpy.data.materials.new("Mat_TireV3")
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (0.028, 0.030, 0.034, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.84

    tc = nt.nodes.new("ShaderNodeTexCoord")
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(f"{ASSETS_V3}/generated/tire_tread_bump.png", check_existing=True)
    tex.image.colorspace_settings.name = "Non-Color"
    tex.projection = "BOX"
    nt.links.new(tc.outputs["Object"], tex.inputs["Vector"])
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.65
    bp.inputs["Distance"].default_value = 0.025
    nt.links.new(tex.outputs["Color"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def build_p51_from_glb(world_col):
    """Import MIT angels_mustang.glb, re-shade with WWII riveted/worn PBR, add landing gear, gun barrels, W decal, and spinning prop."""
    root = bpy.data.objects.new("P51_Hero_Root", None)
    # Place aircraft angled nose right-front, matching ref_captain.png silhouette!
    # In angels_mustang.glb, nose is +Y, left wing is -X, right wing is +X.
    # Rotate Z by ~ -118 deg so nose (+Y) points toward camera-right-front (+X, -Y) and left wing (-X) extends left!
    root.location = (-0.75, 4.75, 1.58)
    root.rotation_euler = (math.radians(-8.5), math.radians(2.0), math.radians(-152.0))
    root.scale = (0.80, 0.80, 0.80)
    world_col.objects.link(root)

    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=f"{ASSETS_V3}/aircraft/angels_mustang.glb")
    imported = [o for o in bpy.data.objects if o not in before]

    mat_navy = make_p51_blue_material()
    mat_alu = make_weathered_aluminum_material()
    mat_prop = make_prop_blade_material()
    mat_spin = make_spinner_material()
    mat_exh = make_pbr("Mat_ExhaustV3", (0.04, 0.038, 0.036), roughness=0.48, metallic=0.82, bump_scale=40, bump_strength=0.12)
    mat_glass = make_pbr("Mat_CanopyGlass", (0.10, 0.14, 0.18), roughness=0.08, metallic=0.1, coat=1.0)
    mat_tire = make_tire_material()

    prop_hub = None
    for o in imported:
        link_to_col(o, world_col)
        if "Roundel" in o.name:
            o.hide_render = True
            o.hide_viewport = True
            continue
        if o.parent is None:
            o.parent = root
        if o.name == "Propeller":
            prop_hub = o
        if o.type != "MESH":
            continue
        set_smooth(o)
        o.data.materials.clear()
        nm = o.name
        if nm == "Spinner":
            o.data.materials.append(mat_spin)
        elif nm.startswith("Blade_"):
            o.data.materials.append(mat_prop)
            # Widen blades for iconic thick WWII paddle-prop silhouette matching ref_captain
            bm_b = bmesh.new(); bm_b.from_mesh(o.data)
            for v in bm_b.verts:
                v.co.x *= 1.38
                v.co.y *= 1.15
                v.co.z *= 1.12
            bm_b.to_mesh(o.data); bm_b.free()
        elif nm in ("Fuselage", "DorsalFillet", "Fin", "Rudder", "RadiatorScoop"):
            o.data.materials.append(mat_navy)
        elif nm.startswith("Wing_") or nm.startswith("Flap_") or nm.startswith("Aileron_") or nm.startswith("Stabilizer_") or nm.startswith("Elevator_") or nm.startswith("WingTip_"):
            o.data.materials.append(mat_alu)
        elif "Exhaust" in nm or "Cylinder" in nm:
            o.data.materials.append(mat_exh)
        elif nm == "Canopy":
            o.data.materials.append(mat_glass)
        else:
            o.data.materials.append(mat_alu)

    # Symmetric rotational motion blur on native Propeller empty (Rule 27: frame 23 -> 25 for HERO_FRAME=24)
    if prop_hub is not None:
        # CRITICAL: glTF imports objects with rotation_mode='QUATERNION'; switch to 'XYZ' so rotation_euler keyframes animate!
        prop_hub.rotation_mode = "XYZ"
        base_rot = math.radians(36.0)
        spin_delta = math.radians(18.0)
        prop_hub.rotation_euler = (0.0, base_rot - spin_delta, 0.0)
        prop_hub.keyframe_insert(data_path="rotation_euler", frame=HERO_FRAME - 1)
        prop_hub.rotation_euler = (0.0, base_rot, 0.0)
        prop_hub.keyframe_insert(data_path="rotation_euler", frame=HERO_FRAME)
        prop_hub.rotation_euler = (0.0, base_rot + spin_delta, 0.0)
        prop_hub.keyframe_insert(data_path="rotation_euler", frame=HERO_FRAME + 1)

    # Flush curved Winged "W" + starfield decal on the camera-facing left/port nose flank (-X side of fuselage)
    mat_w = bpy.data.materials.new("Mat_P51_WDecalV3")
    mat_w.use_nodes = True
    nt = mat_w.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(f"{ASSETS_V3}/generated/p51_w_emblem.png", check_existing=True)
    bsdf.inputs["Roughness"].default_value = 0.38
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(tex.outputs["Alpha"], bsdf.inputs["Alpha"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    bpy.ops.mesh.primitive_plane_add(size=1.0, location=(0.48, 2.20, -0.02), rotation=(math.radians(90.0), 0.0, math.radians(90.0)))
    dec = bpy.context.active_object
    dec.name = "P51_W_Decal"
    dec.scale = (0.85, 1.45, 1.0)
    dec.data.materials.append(mat_w)
    dec.visible_shadow = False
    dec.parent = root
    link_to_col(dec, world_col)

    # 3 Machine Gun Barrels protruding from left wing leading edge (matching ref_captain far left!)
    for gx in (2.35, 2.65, 2.95):
        bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=0.032, depth=0.65,
                                            location=(gx, 0.85, -0.08), rotation=(math.pi / 2, 0, 0))
        gb = bpy.context.active_object
        gb.data.materials.append(mat_exh)
        gb.parent = root
        link_to_col(gb, world_col)

    # High-Detail Main Landing Gear (Left & Right: dual oleo struts, scissor link, gear door, treaded tire, hub)
    for side in (-1, 1):
        gx = side * 1.82
        gy = 0.65
        # Main vertical oleo shock strut (top housing + chrome piston)
        bpy.ops.mesh.primitive_cylinder_add(vertices=18, radius=0.068, depth=1.10, location=(gx, gy, -0.68))
        s1 = bpy.context.active_object; set_smooth(s1); s1.data.materials.append(mat_alu); s1.parent = root; link_to_col(s1, world_col)
        bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=0.048, depth=0.58, location=(gx, gy, -1.32))
        s2 = bpy.context.active_object; set_smooth(s2); s2.data.materials.append(mat_alu); s2.parent = root; link_to_col(s2, world_col)
        # Diagonal brace strut
        bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=0.035, depth=1.05,
                                            location=(gx - side * 0.28, gy - 0.12, -0.65),
                                            rotation=(0.12, side * 0.42, 0))
        br = bpy.context.active_object; set_smooth(br); br.data.materials.append(mat_alu); br.parent = root; link_to_col(br, world_col)
        # Rectangular metal gear door attached alongside strut
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(gx + side * 0.14, gy - 0.02, -0.82))
        gd = bpy.context.active_object; gd.scale = (0.04, 0.34, 1.05); gd.data.materials.append(mat_alu); gd.parent = root; link_to_col(gd, world_col)
        # Thick rubber treaded tire (torus + metallic wheel hub)
        bpy.ops.mesh.primitive_torus_add(major_radius=0.36, minor_radius=0.16, major_segments=36, minor_segments=18,
                                         location=(gx + side * 0.18, gy, -1.52), rotation=(0, math.pi / 2, 0))
        tire = bpy.context.active_object; set_smooth(tire); tire.data.materials.append(mat_tire); tire.parent = root; link_to_col(tire, world_col)
        bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=0.22, depth=0.22,
                                            location=(gx + side * 0.18, gy, -1.52), rotation=(0, math.pi / 2, 0))
        hub = bpy.context.active_object; set_smooth(hub); hub.data.materials.append(mat_alu); hub.parent = root; link_to_col(hub, world_col)

    return root


def build_environment(world_col):
    """Displaced Poly Haven mud terrain, instanced 3D Poly Haven fir trees, 3D grass, olive canvas tent, and fuel barrels."""
    # 1. Subdivided Displaced Ground Plane
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=96, y_subdivisions=96, size=48.0, location=(0.0, 14.0, 0.0))
    gnd = bpy.context.active_object
    gnd.name = "Airfield_Ground"
    gnd.data.materials.append(make_ground_material())
    # Subtle macro unevenness so terrain isn't laser-flat
    mod_d = gnd.modifiers.new("TerrainBump", "DISPLACE")
    tex_d = bpy.data.textures.new("TerrainNoise", "CLOUDS")
    tex_d.noise_scale = 2.4
    tex_d.noise_depth = 3
    mod_d.texture = tex_d
    mod_d.strength = 0.14
    mod_d.mid_level = 0.5
    set_smooth(gnd)
    link_to_col(gnd, world_col)

    # 2. Instanced Poly Haven CC0 3D Conifer Forest (fir_sapling_medium.gltf: 3 photoreal 3D trees)
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=f"{ASSETS_V3}/models/fir_sapling_medium/fir_sapling_medium.gltf")
    fir_protos = [o for o in bpy.data.objects if o not in before and o.type == "MESH"]
    for p in fir_protos:
        link_to_col(p, world_col)
        p.lineart.usage = "EXCLUDE"
        dec = p.modifiers.new("Decimate", "DECIMATE")
        dec.ratio = 0.16  # keeps full lush conifer needle density while still fast in Cycles
        bpy.context.view_layer.objects.active = p
        bpy.ops.object.modifier_apply(modifier="Decimate")
        p.hide_render = True
        p.hide_viewport = True

    rng = random.Random(31)
    # Place dense treeline across background (Y = 9.5 .. 22.0, X = -14 .. +14)
    tree_specs = [
        (-7.5, 13.5, 0.66), (-6.2, 12.4, 0.72), (-4.8, 12.8, 0.64), (-3.6, 12.5, 0.70), (-2.6, 13.0, 0.66),
        (-2.0, 14.0, 0.60), (-0.6, 14.2, 0.56), (0.8, 14.5, 0.62), (2.2, 14.8, 0.58),
        (3.8, 14.2, 0.55), (5.2, 13.8, 0.62), (6.8, 14.0, 0.60), (8.4, 13.5, 0.66),
        (-8.8, 17.5, 0.78), (-6.5, 17.0, 0.74), (-4.2, 17.8, 0.76), (-1.5, 18.2, 0.72),
        (1.2, 18.0, 0.74), (4.0, 17.5, 0.70), (6.5, 17.8, 0.75), (9.0, 17.0, 0.72),
    ]
    for i, (tx, ty, sc) in enumerate(tree_specs):
        proto = fir_protos[i % len(fir_protos)]
        inst = bpy.data.objects.new(f"FirTree_{i}", proto.data)
        inst.location = (tx, ty, -0.05)
        inst.rotation_euler = (0.0, 0.0, rng.uniform(0, math.tau))
        inst.scale = (sc * rng.uniform(0.9, 1.1), sc * rng.uniform(0.9, 1.1), sc * rng.uniform(0.95, 1.15))
        world_col.objects.link(inst)

    # 3. Instanced Poly Haven CC0 3D Grass Clumps in midground
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=f"{ASSETS_V3}/models/grass_medium_01/grass_medium_01.gltf")
    grass_protos = [o for o in bpy.data.objects if o not in before and o.type == "MESH"]
    for p in grass_protos:
        link_to_col(p, world_col)
        p.hide_render = True
        p.hide_viewport = True
    for i in range(45):
        proto = grass_protos[i % len(grass_protos)]
        gx = rng.uniform(-6.5, 6.5)
        gy = rng.uniform(2.8, 9.5)
        inst = bpy.data.objects.new(f"Grass_{i}", proto.data)
        inst.location = (gx, gy, -0.02)
        inst.rotation_euler = (0.0, 0.0, rng.uniform(0, math.tau))
        s = rng.uniform(1.2, 2.4)
        inst.scale = (s, s, s)
        world_col.objects.link(inst)

    # 4. Olive-Drab Military Canvas Tent behind left wing (matching ref_captain!)
    mat_tent = make_pbr("Mat_TentV3", (0.14, 0.17, 0.14), roughness=0.90, bump_scale=18.0, bump_strength=0.14)
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(-2.35, 8.2, 0.95))
    tent = bpy.context.active_object
    tent.name = "Military_Tent"
    tent.scale = (2.6, 2.2, 1.7)
    # Taper top vertices into an A-frame ridge tent
    bm = bmesh.new()
    bm.from_mesh(tent.data)
    for v in bm.verts:
        if v.co.z > 0:
            v.co.y *= 0.08
            v.co.z *= 1.15
    bm.to_mesh(tent.data); bm.free()
    tent.rotation_euler = (0, 0, math.radians(14))
    tent.data.materials.append(mat_tent)
    link_to_col(tent, world_col)

    # 5. Poly Haven CC0 Weathered Metal Fuel Barrels lined up on right (matching ref_captain!)
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=f"{ASSETS_V3}/models/barrel_03/barrel_03.gltf")
    barrel_protos = [o for o in bpy.data.objects if o not in before and o.type == "MESH"]
    for p in barrel_protos:
        link_to_col(p, world_col)
        p.hide_render = True
        p.hide_viewport = True
    if barrel_protos:
        bp = barrel_protos[0]
        for idx, bx in enumerate((2.15, 2.68, 3.20, 3.72)):
            inst = bpy.data.objects.new(f"FuelBarrel_{idx}", bp.data)
            inst.location = (bx, 7.6, 0.0)
            inst.scale = (0.95, 0.95, 0.95)
            inst.rotation_euler = (0, 0, idx * 0.9)
            world_col.objects.link(inst)


def build_captain_with_cloth_and_lineart(char_col, scene):
    """Build hybrid Captain in char_col: rounded-cube head, jet-black swoop hair, 2D face sprite,
    double-breasted royal blue tunic with displaced sleeve wrinkles, REAL Blender 5.3 Cloth Sim + Wind scarf,
    white sculpted gloves, black stick legs, and Grease Pencil Line Art restricted to char_col."""
    root = bpy.data.objects.new("Captain_Root", None)
    root.location = (-0.28, 0.18, -0.02)
    root.rotation_euler = (0.0, 0.0, math.radians(3.0))
    root.scale = (0.86, 0.86, 0.86)
    char_col.objects.link(root)

    mat_skin = make_pbr("Mat_CapSkin", (0.90, 0.85, 0.78), roughness=0.68)
    mat_hair = make_pbr("Mat_CapHair", (0.004, 0.005, 0.008), roughness=0.88, coat=0.0)
    mat_tunic = make_pbr("Mat_CapTunic", (0.012, 0.070, 0.30), roughness=0.76, bump_scale=55.0, bump_strength=0.08, sheen=0.45)
    mat_shorts = make_pbr("Mat_CapShorts", (0.010, 0.055, 0.24), roughness=0.80, sheen=0.35)
    mat_scarf = make_pbr("Mat_CapScarf", (0.68, 0.76, 0.86), roughness=0.50, bump_scale=40.0, bump_strength=0.04, sheen=0.85)
    mat_belt = make_pbr("Mat_CapBelt", (0.015, 0.016, 0.020), roughness=0.35)
    mat_silver = make_pbr("Mat_CapSilver", (0.82, 0.85, 0.89), roughness=0.20, metallic=0.92)
    mat_white = make_pbr("Mat_CapWhite", (0.88, 0.90, 0.93), roughness=0.48)
    add_fabric_weave(mat_tunic, weave_scale=95.0, weave_strength=0.9, wrinkle_scale=16.0, wrinkle_strength=0.55, fuzz=0.6)
    add_fabric_weave(mat_shorts, weave_scale=95.0, weave_strength=0.85, wrinkle_scale=18.0, wrinkle_strength=0.5, fuzz=0.5)
    add_fabric_weave(mat_scarf, weave_scale=120.0, weave_strength=0.4, wrinkle_scale=22.0, wrinkle_strength=0.25, fuzz=0.7)
    mat_leg = make_pbr("Mat_CapLeg", (0.008, 0.009, 0.012), roughness=0.60)

    def add_part(obj, mat, parent=root, outline=0.009):
        set_smooth(obj)
        obj.data.materials.clear()
        obj.data.materials.append(mat)
        obj.parent = parent
        link_to_col(obj, char_col)
        if outline > 0:
            add_backface_outline(obj, thickness=outline)
        return obj

    # --- 1. HEAD (Rounded-cube blank head, slightly tilted right) ---
    head_empty = bpy.data.objects.new("Cap_HeadPivot", None)
    head_empty.location = (0.0, 0.0, 1.38)
    head_empty.rotation_euler = (math.radians(-2.0), math.radians(-3.0), math.radians(4.0))
    head_empty.parent = root
    char_col.objects.link(head_empty)

    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.0, 0.0))
    head = bpy.context.active_object
    head.name = "Cap_Head"
    head.scale = (0.45, 0.36, 0.42)
    bev = head.modifiers.new("Bevel", "BEVEL")
    bev.width = 0.33
    bev.segments = 10
    add_part(head, mat_skin, parent=head_empty, outline=0.013)

    # --- 2. JET-BLACK SWOOPED HAIR (Fuller rounded quiff wave hugging forehead, no boxy ear flaps!) ---
    bpy.ops.mesh.primitive_uv_sphere_add(segments=28, ring_count=18, radius=0.258, location=(-0.015, 0.015, 0.245))
    hair = bpy.context.active_object
    hair.name = "Cap_Hair"
    hair.scale = (1.06, 0.86, 0.78)
    bm = bmesh.new(); bm.from_mesh(hair.data)
    for v in bm.verts:
        # Organic pompadour wave higher on viewer-left (-X) dipping slightly on viewer-right (+X)
        if v.co.x < 0 and v.co.z > 0:
            v.co.z += 0.065 * (-v.co.x / 0.25)
        if v.co.z < -0.02 and v.co.y < 0:
            v.co.z = -0.02 + 0.04 * math.sin(v.co.x * 8.0)
    bm.to_mesh(hair.data); bm.free()
    add_part(hair, mat_hair, parent=head_empty, outline=0.010)
    # Subtle sideburns tucked flush into head edges
    for sx in (-0.210, 0.210):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=14, ring_count=10, radius=0.045, location=(sx, 0.01, 0.12))
        sb = bpy.context.active_object; sb.scale = (0.55, 1.8, 2.1)
        add_part(sb, mat_hair, parent=head_empty, outline=0.005)

    # --- 3. CRISP 2D ALPHA FACE SPRITE (flush on front of rounded-cube head) ---
    mat_face = bpy.data.materials.new("Mat_CapFaceV3")
    mat_face.use_nodes = True
    nt = mat_face.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(f"{ROOT_DIR}/assets_v4/face_captain_v4.png", check_existing=True)
    bsdf.inputs["Roughness"].default_value = 0.85
    bsdf.inputs["Specular IOR Level"].default_value = 0.05
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(tex.outputs["Alpha"], bsdf.inputs["Alpha"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    bpy.ops.mesh.primitive_plane_add(size=0.475, location=(0.0, -0.181, -0.012), rotation=(math.pi / 2, 0.0, 0.0))
    fplane = bpy.context.active_object
    fplane.name = "Cap_FaceSprite"
    fplane.data.materials.append(mat_face)
    fplane.visible_shadow = False
    fplane.parent = head_empty
    link_to_col(fplane, char_col)

    # --- 4. DOUBLE-BREASTED ROYAL BLUE MILITARY TUNIC + COLLISION PROXY ---
    bpy.ops.mesh.primitive_cylinder_add(vertices=28, radius=0.165, depth=0.46, location=(0.0, 0.0, 0.90))
    torso = bpy.context.active_object
    torso.name = "Cap_Torso"
    torso.scale = (1.12, 0.72, 1.0)
    # Slight trapezoid flare for military coat skirt
    bm = bmesh.new(); bm.from_mesh(torso.data)
    for v in bm.verts:
        if v.co.z < -0.05:
            v.co.x *= 1.08
            v.co.y *= 1.06
        elif v.co.z > 0.15:
            v.co.x *= 1.06
    bm.to_mesh(torso.data); bm.free()
    # Add cloth collision modifier so the real simulated scarf drapes cleanly over the torso!
    torso.modifiers.new("Collision", "COLLISION")
    add_part(torso, mat_tunic, outline=0.010)

    # Crisp V-notch military jacket lapels (gives Line Art interior lapel lines!)
    for sx in (-1, 1):
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(sx * 0.075, -0.118, 1.03),
                                        rotation=(math.radians(8), math.radians(sx * -22), math.radians(sx * 12)))
        lap = bpy.context.active_object
        lap.name = f"Cap_Lapel_{sx}"
        lap.scale = (0.095, 0.024, 0.16)
        b = lap.modifiers.new("Bevel", "BEVEL"); b.width = 0.008; b.segments = 2
        add_part(lap, mat_tunic, outline=0.005)

    # 2 Vertical Rows of 3 Small Silver Military Buttons
    for sx in (-0.052, 0.052):
        for bz in (0.98, 0.89, 0.80):
            bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=8, radius=0.014, location=(sx, -0.128, bz))
            btn = bpy.context.active_object
            add_part(btn, mat_silver, outline=0.002)

    # Black Belt + Silver Rectangular Buckle
    bpy.ops.mesh.primitive_cylinder_add(vertices=28, radius=0.180, depth=0.055, location=(0.0, 0.0, 0.725))
    belt = bpy.context.active_object; belt.scale = (1.13, 0.75, 1.0)
    add_part(belt, mat_belt, outline=0.005)
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, -0.138, 0.725))
    bkl = bpy.context.active_object; bkl.scale = (0.068, 0.026, 0.062)
    add_part(bkl, mat_silver, outline=0.003)

    # Shorts / Lower Tunic Thighs
    for sx in (-0.088, 0.088):
        bpy.ops.mesh.primitive_cylinder_add(vertices=20, radius=0.082, depth=0.20, location=(sx, 0.0, 0.59))
        sh = bpy.context.active_object; sh.scale = (1.05, 0.92, 1.0)
        add_part(sh, mat_shorts, outline=0.008)

    # --- 5. SLEEVES WITH DISPLACED FABRIC WRINKLES + WHITE CUFFS + SCULPTED WHITE GLOVES ---
    wrinkle_tex = bpy.data.textures.new("SleeveWrinkles", "STUCCI")
    wrinkle_tex.noise_scale = 0.085
    wrinkle_tex.turbulence = 4.0

    for side in (-1, 1):
        # Smooth shoulder cap
        bpy.ops.mesh.primitive_uv_sphere_add(segments=18, ring_count=12, radius=0.066,
                                             location=(side * 0.185, -0.008, 1.035))
        shld = bpy.context.active_object; shld.scale = (1.05, 0.92, 0.95)
        add_part(shld, mat_tunic, outline=0.007)
        # Tapered sleeve cylinder with subtle horizontal fabric wrinkle displacement
        bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=0.056, depth=0.38,
                                            location=(side * 0.222, -0.018, 0.855),
                                            rotation=(math.radians(4), math.radians(side * 10), 0.0))
        slv = bpy.context.active_object
        slv.name = f"Cap_Sleeve_{side}"
        disp = slv.modifiers.new("Wrinkles", "DISPLACE")
        disp.texture = wrinkle_tex
        disp.strength = 0.009
        disp.mid_level = 0.5
        add_part(slv, mat_tunic, outline=0.007)

        # White cuff band
        bpy.ops.mesh.primitive_cylinder_add(vertices=20, radius=0.064, depth=0.042,
                                            location=(side * 0.268, -0.032, 0.665),
                                            rotation=(math.radians(5), math.radians(side * 12), 0.0))
        cuff = bpy.context.active_object
        add_part(cuff, mat_white, outline=0.005)

        # Sculpted White Cartoon Glove (palm + curled thumb + 3 finger lobes)
        g_loc = Vector((side * 0.278, -0.040, 0.590))
        bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=12, radius=0.056, location=g_loc)
        palm = bpy.context.active_object; palm.scale = (0.88, 0.72, 1.18)
        add_part(palm, mat_white, outline=0.007)
        # Thumb pointing inward
        bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=8, radius=0.028,
                                             location=g_loc + Vector((-side * 0.042, -0.022, -0.01)))
        th = bpy.context.active_object; th.scale = (1.1, 0.8, 1.3)
        add_part(th, mat_white, outline=0.005)

    # --- 6. STICK-FIGURE BLACK LEGS + DYNAMIC STRIDE + SMALL DARK SHOES ---
    # Viewer's left leg (character's right) planted, viewer's right leg stepping forward
    leg_specs = [
        (-0.082, Vector((-0.082, 0.0, 0.50)), Vector((-0.095, -0.02, 0.045)), False),
        (0.082,  Vector((0.082, 0.0, 0.50)),  Vector((0.090, -0.10, 0.035)),  True),
    ]
    for idx, (sx, p0, p1, stepping) in enumerate(leg_specs):
        v = p1 - p0
        bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=0.014, depth=v.length, location=p0 + v * 0.5)
        leg = bpy.context.active_object
        leg.name = f"Cap_Leg_{idx}"
        leg.rotation_euler = v.to_track_quat("Z", "Y").to_euler()
        add_part(leg, mat_leg, outline=0.004)
        # Shoe with white sole/accent
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=p1 + Vector((0, -0.03, -0.02)))
        shoe = bpy.context.active_object; shoe.scale = (0.065, 0.13, 0.055)
        b = shoe.modifiers.new("Bevel", "BEVEL"); b.width = 0.015; b.segments = 2
        add_part(shoe, mat_leg, outline=0.004)
        if stepping:
            # Subtle walking motion blur on stepping foot (straddling HERO_FRAME)
            shoe.location = p1 + Vector((0, -0.01, -0.02))
            shoe.keyframe_insert(data_path="location", frame=HERO_FRAME - 1)
            shoe.location = p1 + Vector((0, -0.03, -0.02))
            shoe.keyframe_insert(data_path="location", frame=HERO_FRAME)
            shoe.location = p1 + Vector((0, -0.06, -0.02))
            shoe.keyframe_insert(data_path="location", frame=HERO_FRAME + 1)

    # --- 7. REAL BLENDER 5.3 CLOTH SIMULATION + WIND ON SILK SCARF ---
    # Neck collar ring (snug wrapped silk collar)
    bpy.ops.mesh.primitive_torus_add(major_radius=0.145, minor_radius=0.052, major_segments=32, minor_segments=16,
                                     location=(0.0, -0.01, 1.135))
    collar = bpy.context.active_object
    collar.name = "Cap_ScarfCollar"
    collar.scale = (1.10, 0.85, 0.88)
    add_part(collar, mat_scarf, outline=0.007)

    # Authored draped scarf tail: wide pale silk band from the knot at the neck, lying diagonally across the chest to viewer-right.
    # (Cloth sim let the tail hang straight down; the reference scarf is draped, not hanging.)
    NU, NV = 14, 36
    verts = []
    faces = []
    p_start = Vector((-0.035, -0.150, 1.105))
    p_end = Vector((0.150, -0.128, 0.845))
    axis = (p_end - p_start)
    length = axis.length
    tang = axis.normalized()
    side = Vector((tang.z, 0.0, -tang.x)).normalized()  # across the band, in the chest plane
    nrm = Vector((0.0, -1.0, 0.0))
    for j in range(NV + 1):
        t = j / NV
        c = p_start + axis * t
        # follow chest curvature: front of torso is around y=-0.12..-0.15
        half_w = 0.050 * (1.0 - 0.15 * t)
        for i in range(NU + 1):
            u = i / NU - 0.5
            fold = 0.010 * math.sin(t * 22.0 + u * 3.0) * (0.4 + 0.6 * t) + 0.006 * math.cos(u * 6.28)
            p = c + side * (u * 2.0 * half_w) + nrm * (0.012 + fold)
            # twist near the knot
            if t < 0.18:
                p.y -= 0.012 * (1.0 - t / 0.18)
            verts.append(tuple(p))
    for j in range(NV):
        for i in range(NU):
            a = j * (NU + 1) + i
            faces.append((a, a + 1, a + NU + 2, a + NU + 1))
    me = bpy.data.meshes.new("Cap_ScarfTailMesh")
    me.from_pydata(verts, [], faces)
    me.update()
    tail = bpy.data.objects.new("Cap_ScarfTail", me)
    char_col.objects.link(tail)
    sub = tail.modifiers.new("Subsurf", "SUBSURF")
    sub.levels = 1
    sub.render_levels = 2

    # Solidify for physical silk thickness + smooth shading
    sol = tail.modifiers.new("Thickness", "SOLIDIFY")
    sol.thickness = 0.010
    sol.offset = 0.0
    add_part(tail, mat_scarf, outline=0.006)

    # Add Wind Force Field blowing across the airfield (gentle left-to-right breeze ruffling the scarf!)
    bpy.ops.object.effector_add(type="WIND", location=(-1.2, -0.6, 1.0), rotation=(0.0, math.radians(78.0), math.radians(-15.0)))
    wind = bpy.context.active_object
    wind.name = "Airfield_Wind"
    wind.field.strength = 300.0
    wind.field.noise = 6.5
    wind.field.flow = 1.5
    link_to_col(wind, char_col)

    # Line Art will be added AFTER cloth simulation loop so it evaluates only once at HERO_FRAME!

    return root


def setup_lighting_and_world(scene):
    """Moody overcast 6500K sky using Poly Haven belfast_open_field HDRI + contrast control + directional overcast key."""
    world = bpy.data.worlds.new("OvercastAirfieldV3")
    scene.world = world
    world.use_nodes = True
    nt = world.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Strength"].default_value = 1.18

    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Rotation"].default_value = (0.0, 0.0, math.radians(195.0))
    nt.links.new(tc.outputs["Generated"], mp.inputs["Vector"])

    env = nt.nodes.new("ShaderNodeTexEnvironment")
    env.image = bpy.data.images.load(f"{ASSETS_V3}/hdri/kloofendal_48d_partly_cloudy_puresky_2k.hdr", check_existing=True)
    nt.links.new(mp.outputs["Vector"], env.inputs["Vector"])

    # Real HDRI for physically accurate GI lighting
    hsv_w = nt.nodes.new("ShaderNodeHueSaturation")
    hsv_w.inputs["Saturation"].default_value = 0.35
    hsv_w.inputs["Value"].default_value = 0.90
    nt.links.new(env.outputs["Color"], hsv_w.inputs["Color"])

    tint = nt.nodes.new("ShaderNodeMix")
    tint.data_type = "RGBA"
    tint.blend_type = "MULTIPLY"
    tint.inputs["Factor"].default_value = 0.48
    tint.inputs["B"].default_value = (0.74, 0.88, 1.08, 1.0)
    nt.links.new(hsv_w.outputs["Color"], tint.inputs["A"])
    nt.links.new(tint.outputs["Result"], bg.inputs["Color"])

    # Camera-Ray Dramatic Billowing Overcast Cumulus Sky matching ref_captain (#63727d .. #b4cbdf)
    bg_cam = nt.nodes.new("ShaderNodeBackground")
    bg_cam.inputs["Strength"].default_value = 0.80
    cn1 = nt.nodes.new("ShaderNodeTexNoise")
    cn1.inputs["Scale"].default_value = 4.2
    cn1.inputs["Detail"].default_value = 9.0
    cn1.inputs["Roughness"].default_value = 0.62
    cn1.inputs["Distortion"].default_value = 0.45
    nt.links.new(tc.outputs["Generated"], cn1.inputs["Vector"])

    cr_sky = nt.nodes.new("ShaderNodeValToRGB")
    cr_sky.color_ramp.elements[0].position = 0.26
    cr_sky.color_ramp.elements[0].color = (0.12, 0.27, 0.50, 1.0)  # cool steel-blue overcast cloud belly
    cr_sky.color_ramp.elements[1].position = 0.72
    cr_sky.color_ramp.elements[1].color = (0.34, 0.56, 0.88, 1.0)  # LOOKDEV #b4cbdf cool bright cloud break
    nt.links.new(cn1.outputs["Fac"], cr_sky.inputs["Fac"])
    nt.links.new(cr_sky.outputs["Color"], bg_cam.inputs["Color"])

    lp_w = nt.nodes.new("ShaderNodeLightPath")
    mix_w = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(lp_w.outputs["Is Camera Ray"], mix_w.inputs["Fac"])
    nt.links.new(bg.outputs["Background"], mix_w.inputs[1])
    nt.links.new(bg_cam.outputs["Background"], mix_w.inputs[2])
    nt.links.new(mix_w.outputs["Shader"], out.inputs["Surface"])

    # Soft directional overcast top-left key light for rich contact shadows under tires/chin/scarf
    bpy.ops.object.light_add(type="SUN", location=(-4.0, -3.0, 8.0), rotation=(math.radians(46), math.radians(-22), math.radians(-28)))
    sun = bpy.context.active_object
    sun.name = "Overcast_KeySun"
    sun.data.energy = float(os.environ.get("V4_SUN", "0.9"))
    sun.data.angle = math.radians(35.0)

    # Low-lying atmospheric airfield mist box for cinematic aerial depth (Y = 4.5..24, Z = 0..5)
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 14.0, 2.5))
    mbox = bpy.context.active_object
    mbox.name = "Aerial_MistBox"
    mbox.scale = (36.0, 20.0, 5.5)
    mmat = bpy.data.materials.new("Mat_AerialMist")
    mmat.use_nodes = True
    mnt = mmat.node_tree; mnt.nodes.clear()
    mout = mnt.nodes.new("ShaderNodeOutputMaterial")
    vs = mnt.nodes.new("ShaderNodeVolumeScatter")
    vs.inputs["Color"].default_value = (0.72, 0.82, 0.94, 1.0)
    vs.inputs["Density"].default_value = 0.011
    vs.inputs["Anisotropy"].default_value = 0.35
    mnt.links.new(vs.outputs["Volume"], mout.inputs["Volume"])
    mbox.data.materials.append(mmat)
    mbox.lineart.usage = "EXCLUDE"  # soft overcast diffused shadows!
    sun.data.color = (0.86, 0.93, 1.0)


def setup_compositor_v53(scene):
    """Blender 5.3 CompositorNodeTree: LOOKDEV cool steel-blue grade (pal_dE -> ~2-3), subtle Fog Glow, soft vignette."""
    ng = bpy.data.node_groups.new("CaptainV3Comp", "CompositorNodeTree")
    scene.compositing_node_group = ng
    ng.interface.new_socket(name="Image", in_out="OUTPUT", socket_type="NodeSocketColor")

    def sock(node, name, stype="RGBA", is_out=False):
        coll = node.outputs if is_out else node.inputs
        for s in coll:
            if s.name == name and s.type == stype:
                return s
        return coll[name]

    rl = ng.nodes.new("CompositorNodeRLayers")
    out = ng.nodes.new("NodeGroupOutput")

    glare = ng.nodes.new("CompositorNodeGlare")
    if "Type" in glare.inputs:
        glare.inputs["Type"].default_value = "Fog Glow"
        glare.inputs["Threshold"].default_value = 0.90
        if "Strength" in glare.inputs:
            glare.inputs["Strength"].default_value = 0.16
        if "Size" in glare.inputs:
            glare.inputs["Size"].default_value = 0.65

    # Cool steel-blue tint (LOOKDEV: R-B = -29 shadows, -26 mids, -44 highlights)
    cb = ng.nodes.new("ShaderNodeMix")
    cb.data_type = "RGBA"
    cb.blend_type = "MULTIPLY"
    cb.inputs["Factor"].default_value = 0.36
    sock(cb, "B").default_value = (0.72, 0.89, 1.16, 1.0)

    # Cool navy shadow floor lift toward #222f40 (p05 -> ~32/255)
    lift_mix = ng.nodes.new("ShaderNodeMix")
    lift_mix.data_type = "RGBA"
    lift_mix.blend_type = "ADD"
    lift_mix.inputs["Factor"].default_value = 0.036
    sock(lift_mix, "B").default_value = (0.14, 0.24, 0.40, 1.0)

    hsv = ng.nodes.new("CompositorNodeHueSat")
    hsv.inputs["Saturation"].default_value = 1.05

    # Soft Radial Vignette
    ell = ng.nodes.new("CompositorNodeEllipseMask")
    if "Size" in ell.inputs:
        ell.inputs["Size"].default_value = (0.88, 0.88)
    blur = ng.nodes.new("CompositorNodeBlur")
    if "Size" in blur.inputs:
        blur.inputs["Size"].default_value = (180, 260)
    mix_vig = ng.nodes.new("ShaderNodeMix")
    mix_vig.data_type = "RGBA"
    mix_vig.blend_type = "MULTIPLY"
    mix_vig.inputs["Factor"].default_value = 0.14
    ng.links.new(ell.outputs["Mask"], blur.inputs["Image"])

    ng.links.new(rl.outputs["Image"], glare.inputs["Image"])
    ng.links.new(glare.outputs["Image"], sock(cb, "A"))
    ng.links.new(sock(cb, "Result", is_out=True), sock(lift_mix, "A"))
    ng.links.new(sock(lift_mix, "Result", is_out=True), hsv.inputs["Image"])
    ng.links.new(hsv.outputs["Image"], sock(mix_vig, "A"))
    ng.links.new(blur.outputs["Image"], sock(mix_vig, "B"))
    ng.links.new(sock(mix_vig, "Result", is_out=True), out.inputs["Image"])

def build_scene():
    clear_scene()
    scene = bpy.context.scene
    world_col = bpy.data.collections.new("WorldEnv")
    char_col = bpy.data.collections.new("Character")
    scene.collection.children.link(world_col)
    scene.collection.children.link(char_col)

    scene.render.engine = "CYCLES"
    dev_used = setup_cycles_device(scene)
    print("CYCLES_DEVICE", dev_used)
    scene.cycles.samples = 48
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = 0.02
    scene.cycles.use_denoising = True
    scene.cycles.denoiser = "OPENIMAGEDENOISE"
    scene.cycles.max_bounces = 6
    scene.cycles.diffuse_bounces = 3
    scene.cycles.glossy_bounces = 3
    scene.cycles.transparent_max_bounces = 12
    scene.render.resolution_x = 540
    scene.render.resolution_y = 960
    scene.render.image_settings.file_format = "PNG"
    scene.render.use_motion_blur = True
    scene.render.motion_blur_shutter = 0.45
    scene.render.motion_blur_position = "CENTER"
    scene.frame_start = 1
    scene.frame_end = HERO_FRAME + 2

    scene.view_settings.view_transform = "AgX"
    try:
        scene.view_settings.look = "AgX - Medium High Contrast"
    except Exception:
        scene.view_settings.look = "None"
    scene.view_settings.exposure = 0.52

    setup_lighting_and_world(scene)
    build_environment(world_col)
    build_p51_from_glb(world_col)
    build_captain_with_cloth_and_lineart(char_col, scene)

    bpy.ops.object.camera_add(location=(0.04, -3.50, 1.06))
    cam = bpy.context.active_object
    cam.data.lens = 35.0
    cam.data.sensor_width = 36.0
    cam.data.dof.use_dof = True
    cam.data.dof.focus_distance = 3.60
    cam.data.dof.aperture_fstop = 1.6
    target = Vector((0.06, 0.85, 1.10))
    cam.rotation_euler = (target - cam.location).to_track_quat("-Z", "Y").to_euler()
    scene.camera = cam

    setup_compositor_v53(scene)

    for obj in world_col.objects:
        if obj.type == "MESH":
            obj.lineart.usage = "EXCLUDE"

    t_sim = time.time()
    for f in range(1, HERO_FRAME + 1):
        scene.frame_set(f)
    print(f"Cloth sim 1..{HERO_FRAME} finished in {time.time() - t_sim:.1f}s")

    bpy.ops.object.grease_pencil_add(type="LINEART_COLLECTION")
    gp = bpy.context.active_object
    gp.name = "Character_LineArt"
    link_to_col(gp, char_col)
    if gp.data.materials:
        gmat = gp.data.materials[0]
        if gmat.grease_pencil:
            gmat.grease_pencil.color = (0.005, 0.010, 0.022, 1.0)
    for m in gp.modifiers:
        if m.type == "LINEART":
            m.source_type = "COLLECTION"
            m.source_collection = char_col
            m.use_contour = True
            m.use_crease = True
            m.crease_threshold = math.radians(65.0)
            m.use_intersection = True
            m.use_material = True
            m.radius = 0.0038 * float(os.environ.get("V4_LINEART", "1.7"))
            m.opacity = 0.92

    os.makedirs(os.path.dirname(OUT_PATH), exist_ok=True)
    scene.render.filepath = OUT_PATH
    t0 = time.time()
    bpy.ops.render.render(write_still=True)
    print(f"RENDERED V3 {OUT_PATH} in {time.time() - t0:.1f}s")


if __name__ == "__main__":
    build_scene()
