"""1:1 Frame Match — EXPLOSION Iteration 3 (TRUE Cycles Principled Volume fiery exhaust plume + Blackbody emission + Compositor Fog Glow + wheel-rut road)."""
import math, os, random, sys, time
import bpy
from mathutils import Vector

sys.path.insert(0, "/workspace/engine-research/clone/scripts")
from npc_builder import make_pbr_mat, add_ink_outline
from props_and_sets import create_pine_tree

OUT_PATH = sys.argv[-1] if sys.argv[-1].endswith(".png") else "/workspace/engine-research/clone/renders/frame_match/explosion_iter3.png"


def make_volumetric_fire_mat(name="Mat_VolFire", emission_strength=28.0, density_scale=4.5):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    vol = nt.nodes.new("ShaderNodeVolumePrincipled")
    vol.inputs["Color"].default_value = (0.75, 0.58, 0.45, 1.0)
    vol.inputs["Emission Color"].default_value = (1.0, 0.48, 0.08, 1.0)
    vol.inputs["Blackbody Intensity"].default_value = 0.0

    tc = nt.nodes.new("ShaderNodeTexCoord")
    # Spherical gradient from Object center (0..1 -> 1 at center, 0 at edge)
    grad = nt.nodes.new("ShaderNodeTexGradient"); grad.gradient_type = "QUADRATIC_SPHERE"
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 3.2; noise.inputs["Detail"].default_value = 8.0; noise.inputs["Roughness"].default_value = 0.65

    # Combine gradient * noise for organic billowing cloud
    mul = nt.nodes.new("ShaderNodeMath"); mul.operation = "MULTIPLY"
    dens_ramp = nt.nodes.new("ShaderNodeValToRGB")
    dens_ramp.color_ramp.elements[0].position = 0.14; dens_ramp.color_ramp.elements[0].color = (0, 0, 0, 1)
    dens_ramp.color_ramp.elements[1].position = 0.52; dens_ramp.color_ramp.elements[1].color = (1, 1, 1, 1)

    dens_mul = nt.nodes.new("ShaderNodeMath"); dens_mul.operation = "MULTIPLY"; dens_mul.inputs[1].default_value = density_scale
    em_mul = nt.nodes.new("ShaderNodeMath"); em_mul.operation = "MULTIPLY"; em_mul.inputs[1].default_value = emission_strength

    # Color ramp for hot core (white-yellow) -> warm orange edge
    col_ramp = nt.nodes.new("ShaderNodeValToRGB")
    col_ramp.color_ramp.elements[0].position = 0.15; col_ramp.color_ramp.elements[0].color = (0.95, 0.25, 0.02, 1.0)
    e1 = col_ramp.color_ramp.elements.new(0.45); e1.color = (1.0, 0.62, 0.12, 1.0)
    col_ramp.color_ramp.elements[2].position = 0.78; col_ramp.color_ramp.elements[2].color = (1.0, 0.96, 0.72, 1.0)

    nt.links.new(tc.outputs["Object"], grad.inputs["Vector"])
    nt.links.new(tc.outputs["Object"], noise.inputs["Vector"])
    nt.links.new(grad.outputs["Fac"], mul.inputs[0])
    nt.links.new(noise.outputs["Fac"], mul.inputs[1])
    nt.links.new(mul.outputs["Value"], dens_ramp.inputs["Fac"])
    nt.links.new(dens_ramp.outputs["Color"], dens_mul.inputs[0])
    nt.links.new(dens_mul.outputs["Value"], vol.inputs["Density"])
    nt.links.new(dens_ramp.outputs["Color"], em_mul.inputs[0])
    nt.links.new(em_mul.outputs["Value"], vol.inputs["Emission Strength"])
    nt.links.new(mul.outputs["Value"], col_ramp.inputs["Fac"])
    nt.links.new(col_ramp.outputs["Color"], vol.inputs["Emission Color"])
    nt.links.new(vol.outputs["Volume"], out.inputs["Volume"])
    return mat


def make_rutted_road_mat():
    mat = bpy.data.materials.new("Mat_RuttedRoad")
    mat.use_nodes = True
    nt = mat.node_tree; bsdf = nt.nodes.get("Principled BSDF")
    bsdf.inputs["Roughness"].default_value = 0.78
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    wave = nt.nodes.new("ShaderNodeTexWave"); wave.wave_type = "BANDS"; wave.bands_direction = "X"
    wave.inputs["Scale"].default_value = 2.8; wave.inputs["Distortion"].default_value = 1.4
    noise = nt.nodes.new("ShaderNodeTexNoise"); noise.inputs["Scale"].default_value = 12.0; noise.inputs["Detail"].default_value = 8.0
    mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"; mix.inputs["Factor"].default_value = 0.45
    mix.inputs["A"].default_value = (0.28, 0.30, 0.32, 1.0)
    mix.inputs["B"].default_value = (0.48, 0.50, 0.52, 1.0)
    bump = nt.nodes.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.30
    nt.links.new(tc.outputs["Object"], wave.inputs["Vector"])
    nt.links.new(tc.outputs["Object"], noise.inputs["Vector"])
    nt.links.new(wave.outputs["Fac"], mix.inputs["Factor"])
    nt.links.new(mix.outputs["Result"], bsdf.inputs["Base Color"])
    nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def build_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    col = scene.collection

    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = 48
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = 0.02
    scene.cycles.use_denoising = True
    scene.cycles.denoiser = "OPENIMAGEDENOISE"
    scene.cycles.max_bounces = 4
    scene.cycles.volume_bounces = 2
    scene.cycles.volume_step_rate = 0.5
    scene.render.resolution_x = 540
    scene.render.resolution_y = 960
    scene.render.image_settings.file_format = "PNG"
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Punchy"

    # Compositor Fog Glow for real volumetric fire bloom!
    scene.use_nodes = True
    cnt = scene.node_tree; cnt.nodes.clear()
    rl = cnt.nodes.new("CompositorNodeRLayers")
    glare = cnt.nodes.new("CompositorNodeGlare")
    glare.glare_type = "FOG_GLOW"; glare.quality = "HIGH"; glare.threshold = 0.85; glare.size = 8; glare.mix = 0.25
    comp = cnt.nodes.new("CompositorNodeComposite")
    cnt.links.new(rl.outputs["Image"], glare.inputs["Image"])
    cnt.links.new(glare.outputs["Image"], comp.inputs["Image"])

    # Warm-misty winter sky
    world = bpy.data.worlds.new("ExpWorld")
    scene.world = world; world.use_nodes = True
    wnt = world.node_tree; wnt.nodes.clear()
    wout = wnt.nodes.new("ShaderNodeOutputWorld")
    wbg = wnt.nodes.new("ShaderNodeBackground")
    wbg.inputs["Color"].default_value = (0.58, 0.56, 0.53, 1.0)
    wbg.inputs["Strength"].default_value = 0.95
    wnt.links.new(wbg.outputs["Background"], wout.inputs["Surface"])

    # Bumpy snowy fields with procedural displacement/bump
    snow_mat = make_pbr_mat("Mat_SnowField", (0.58, 0.62, 0.66), roughness=0.90, bump_strength=0.40, bump_scale=3.5)
    bpy.ops.mesh.primitive_plane_add(size=120.0, location=(0, 38.0, 0.0))
    bpy.context.active_object.data.materials.append(snow_mat)

    # Rutted wet French road
    bpy.ops.mesh.primitive_plane_add(size=1.0, location=(0.0, 38.0, 0.03))
    rd = bpy.context.active_object; rd.scale = (4.6, 115.0, 1.0); bpy.ops.object.transform_apply(scale=True)
    rd.data.materials.append(make_rutted_road_mat())

    # Tight double tree-lined French road + snowy field bushes
    rng = random.Random(101)
    for i in range(28):
        y = 3.0 + i * 2.4
        for sx in (-2.75, 2.75):
            create_pine_tree(f"RoadTree_{i}_{sx}", (sx + rng.uniform(-0.2, 0.2), y, 0.0), rng.uniform(2.5, 4.0), col)
    bush_mat = make_pbr_mat("Mat_FieldBush", (0.14, 0.18, 0.15), roughness=0.94, bump_strength=0.45, bump_scale=6.0)
    for i in range(42):
        bx = rng.choice([-1, 1]) * rng.uniform(4.5, 16.0)
        by = rng.uniform(5.0, 62.0)
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=rng.uniform(0.45, 1.05), location=(bx, by, 0.35))
        b = bpy.context.active_object; b.scale = (1.1, 1.2, 0.65); bpy.ops.object.transform_apply(scale=True)
        b.data.materials.append(bush_mat)

    # Distant volumetric fiery tank hit!
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=1.35, location=(0.15, 34.0, 1.1))
    hit_vol = bpy.context.active_object
    hit_vol.data.materials.append(make_volumetric_fire_mat("Mat_DistantFire", emission_strength=38.0, density_scale=5.5))

    # Diagonal streaking M6 Bazooka Rocket from bottom-right pointing up-left at 48 deg!
    p_head = Vector((0.68, 7.8, 10.7))
    p_tail = Vector((1.22, 6.2, 9.7))
    rvec = p_head - p_tail
    mid = (p_head + p_tail) * 0.5
    q = rvec.normalized().to_track_quat("Z", "Y")
    bpy.ops.mesh.primitive_cylinder_add(vertices=20, radius=0.075, depth=rvec.length, location=mid)
    rk = bpy.context.active_object; rk.rotation_euler = q.to_euler()
    rk.data.materials.append(make_pbr_mat("Mat_RocketMetal", (0.14, 0.18, 0.10), roughness=0.45, metallic=0.55))
    add_ink_outline(rk, 0.008)
    # Red warhead band
    bpy.ops.mesh.primitive_cylinder_add(vertices=20, radius=0.088, depth=0.14, location=p_head - rvec.normalized()*0.18)
    band = bpy.context.active_object; band.rotation_euler = q.to_euler()
    band.data.materials.append(make_pbr_mat("Mat_RocketRed", (0.65, 0.10, 0.06), roughness=0.40))

    # TRUE VOLUMETRIC billowing rocket plume (elongated Principled Volume ellipsoid along exhaust axis!)
    dir_back = -rvec.normalized()
    plume_mat = make_volumetric_fire_mat("Mat_RocketVolPlume", emission_strength=34.0, density_scale=4.2)
    for idx, (dist, rx, ry, rz) in enumerate([
        (0.45, 0.35, 0.35, 0.85),
        (1.45, 0.62, 0.62, 1.55),
        (2.85, 0.92, 0.92, 2.25),
        (4.45, 1.15, 1.15, 2.65),
    ]):
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=1.0, location=p_tail + dir_back * dist)
        pv = bpy.context.active_object
        pv.rotation_euler = q.to_euler()
        pv.scale = (rx, ry, rz)
        bpy.ops.object.transform_apply(scale=True)
        pv.data.materials.append(plume_mat)

    # Warm orange point light from rocket exhaust lighting the snow & mist!
    pt_d = bpy.data.lights.new("ExhaustGlow", type="POINT"); pt_d.energy = 1200.0; pt_d.color = (1.0, 0.55, 0.18); pt_d.shadow_soft_size = 0.6
    pt = bpy.data.objects.new("ExhaustGlow", pt_d); pt.location = p_tail + dir_back * 0.8; col.objects.link(pt)

    # Finite mist box enveloping the horizon
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0, 38.0, 8.0))
    mist = bpy.context.active_object; mist.scale = (65.0, 95.0, 18.0); bpy.ops.object.transform_apply(scale=True)
    mf = bpy.data.materials.new("Mat_SnowFog"); mf.use_nodes = True
    mnt = mf.node_tree; mnt.nodes.clear()
    mout = mnt.nodes.new("ShaderNodeOutputMaterial")
    mvol = mnt.nodes.new("ShaderNodeVolumeScatter")
    mvol.inputs["Color"].default_value = (0.76, 0.77, 0.78, 1.0)
    mvol.inputs["Density"].default_value = 0.022
    mnt.links.new(mvol.outputs["Volume"], mout.inputs["Volume"])
    mist.data.materials.append(mf)

    # Crisp low-angle directional winter sun casting long diagonal tree shadows across the snowy road!
    sun_d = bpy.data.lights.new("WinterSun", type="SUN")
    sun_d.energy = 4.6; sun_d.angle = math.radians(2.8); sun_d.color = (1.0, 0.90, 0.78)
    sun = bpy.data.objects.new("WinterSun", sun_d); sun.rotation_euler = (math.radians(74), 0, math.radians(-118)); col.objects.link(sun)

    cam_d = bpy.data.cameras.new("Cam_Exp"); cam_d.lens = 28.0; cam_d.sensor_width = 36.0
    cam = bpy.data.objects.new("Cam_Exp", cam_d); col.objects.link(cam)
    cam.location = (0.0, 2.2, 13.5)
    cam.rotation_euler = (Vector((0.0, 22.0, 0.0)) - cam.location).to_track_quat("-Z", "Y").to_euler()
    scene.camera = cam

    t0 = time.time()
    scene.render.filepath = OUT_PATH
    bpy.ops.render.render(write_still=True)
    print(f"[EXPLOSION MATCH V3] Rendered in {time.time()-t0:.2f}s -> {OUT_PATH}")


build_scene()
