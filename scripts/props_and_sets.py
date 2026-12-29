"""Hero Props & Environments v3 (AgX deep albedos, landing-gear struts, translucent prop blur disc, detailed tank diagram)."""
import math
import random
import bpy
from mathutils import Vector
from npc_builder import make_pbr_mat, add_ink_outline, _link


def setup_world_hdri(hdri_path, strength=1.0, bg_color=(0.55, 0.62, 0.66, 1.0), fog_density=0.0):
    scene = bpy.context.scene
    if not scene.world:
        scene.world = bpy.data.worlds.new("World")
    world = scene.world
    world.use_nodes = True
    nt = world.node_tree
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Strength"].default_value = strength

    if hdri_path:
        env = nt.nodes.new("ShaderNodeTexEnvironment")
        env.image = bpy.data.images.load(hdri_path, check_existing=True)
        nt.links.new(env.outputs["Color"], bg.inputs["Color"])
    else:
        bg.inputs["Color"].default_value = bg_color

    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])

    if fog_density > 0.0:
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0, 8, 8))
        mist = bpy.context.active_object
        mist.name = "FiniteMistBox"
        mist.scale = (55.0, 55.0, 26.0)
        bpy.ops.object.transform_apply(scale=True)
        mat_fog = bpy.data.materials.new("Mat_FiniteMist")
        mat_fog.use_nodes = True
        fnt = mat_fog.node_tree
        fnt.nodes.clear()
        fout = fnt.nodes.new("ShaderNodeOutputMaterial")
        vol = fnt.nodes.new("ShaderNodeVolumeScatter")
        vol.inputs["Color"].default_value = (0.72, 0.80, 0.84, 1.0)
        vol.inputs["Density"].default_value = fog_density
        vol.inputs["Anisotropy"].default_value = 0.5
        fnt.links.new(vol.outputs["Volume"], fout.inputs["Volume"])
        mist.data.materials.append(mat_fog)


def make_prop_blur_mat(name="Mat_PropBlurDisc"):
    """Semi-transparent radial motion-blur propeller disc (Rule 12)."""
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    mix = nt.nodes.new("ShaderNodeMixShader")
    transp = nt.nodes.new("ShaderNodeBsdfTransparent")
    diff = nt.nodes.new("ShaderNodeBsdfDiffuse")
    diff.inputs["Color"].default_value = (0.16, 0.14, 0.12, 1.0)
    mix.inputs["Fac"].default_value = 0.28
    nt.links.new(transp.outputs["BSDF"], mix.inputs[1])
    nt.links.new(diff.outputs["BSDF"], mix.inputs[2])
    nt.links.new(mix.outputs["Shader"], out.inputs["Surface"])
    return mat


def create_pine_tree(name, location, height, col):
    mat_trunk = make_pbr_mat("Mat_PineTrunk", (0.12, 0.07, 0.04), roughness=0.90, bump_strength=0.18)
    mat_needles = make_pbr_mat("Mat_PineNeedles", (0.06, 0.13, 0.06), roughness=0.88, bump_scale=25, bump_strength=0.22, color_var=0.25)
    x, y, z = location
    bpy.ops.mesh.primitive_cylinder_add(vertices=8, radius=height * 0.04, depth=height * 0.35, location=(x, y, z + height * 0.175))
    tr = bpy.context.active_object
    tr.data.materials.append(mat_trunk)
    _link(tr, col)
    for tier, (z_frac, r_frac, h_frac) in enumerate([(0.34, 0.28, 0.36), (0.56, 0.22, 0.32), (0.76, 0.15, 0.28), (0.91, 0.08, 0.20)]):
        bpy.ops.mesh.primitive_cone_add(vertices=9, radius1=height * r_frac, radius2=0.02, depth=height * h_frac,
                                        location=(x, y, z + height * z_frac), rotation=(0, 0, tier * 0.6))
        c = bpy.context.active_object
        c.data.materials.append(mat_needles)
        _link(c, col)


def create_bazooka_tube(name, location, rotation=(0, 0, 0), col=None):
    parent = bpy.data.objects.new(name, None)
    parent.location = location
    parent.rotation_euler = rotation
    (col or bpy.context.scene.collection).objects.link(parent)

    mat_olive = make_pbr_mat("Mat_BazookaOlive", (0.10, 0.14, 0.06), roughness=0.40, metallic=0.60, bump_scale=45, bump_strength=0.10, color_var=0.14)
    mat_dark = make_pbr_mat("Mat_Gunmetal", (0.05, 0.05, 0.06), roughness=0.30, metallic=0.88, bump_strength=0.04)

    bpy.ops.mesh.primitive_cylinder_add(vertices=20, radius=0.044, depth=1.42, rotation=(0, math.pi / 2, 0))
    tube = bpy.context.active_object
    tube.data.materials.append(mat_olive)
    add_ink_outline(tube, 0.006)
    _link(tube, col)
    tube.parent = parent

    bpy.ops.mesh.primitive_cone_add(vertices=20, radius1=0.085, radius2=0.046, depth=0.18,
                                    location=(-0.78, 0, 0), rotation=(0, math.pi / 2, 0))
    cone = bpy.context.active_object
    cone.data.materials.append(mat_dark)
    add_ink_outline(cone, 0.005)
    _link(cone, col)
    cone.parent = parent

    for cx in (-0.38, 0.0, 0.38):
        bpy.ops.mesh.primitive_cylinder_add(vertices=20, radius=0.056, depth=0.07,
                                            location=(cx, 0, 0), rotation=(0, math.pi / 2, 0))
        band = bpy.context.active_object
        band.data.materials.append(mat_dark)
        _link(band, col)
        band.parent = parent

    return parent


def create_piper_l4(name="PiperL4", location=(0, 0, 0), rotation=(0, 0, 0), col=None, with_bazookas=True, flying=True):
    col = col or bpy.context.scene.collection
    root = bpy.data.objects.new(name, None)
    root.location = location
    root.rotation_euler = rotation
    col.objects.link(root)

    mat_olive = make_pbr_mat("Mat_L4_Olive", (0.08, 0.14, 0.07), roughness=0.48, metallic=0.20, bump_scale=22, bump_strength=0.10, color_var=0.16)
    mat_nose = make_pbr_mat("Mat_L4_NoseRust", (0.20, 0.12, 0.06), roughness=0.40, metallic=0.60, bump_scale=30, bump_strength=0.14, color_var=0.20)
    mat_strut = make_pbr_mat("Mat_StrutDark", (0.05, 0.06, 0.05), roughness=0.35, metallic=0.80)
    mat_tire = make_pbr_mat("Mat_Tire", (0.04, 0.04, 0.045), roughness=0.85, bump_scale=50, bump_strength=0.15)
    mat_wood = make_pbr_mat("Mat_PropWood", (0.24, 0.12, 0.05), roughness=0.35, coat=0.3)

    # Lower fuselage hull
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.0, 0.85))
    fuse = bpy.context.active_object
    fuse.scale = (3.4, 0.78, 0.56)
    bpy.ops.object.transform_apply(scale=True)
    bpy.ops.object.modifier_add(type="BEVEL")
    fuse.modifiers["Bevel"].width = 0.08
    fuse.data.materials.append(mat_olive)
    add_ink_outline(fuse, 0.012)
    _link(fuse, col)
    fuse.parent = root

    # "PAPER KITE" 3D stenciled text on fuselage side (-Y facing camera!)
    bpy.ops.object.text_add(location=(0.55, -0.41, 0.80), rotation=(math.pi / 2, 0, 0))
    txt = bpy.context.active_object
    txt.data.body = "PAPER KITE"
    txt.data.size = 0.24
    txt.data.extrude = 0.01
    txt.data.align_x = "CENTER"
    txt.data.materials.append(make_pbr_mat("Mat_StencilWhite", (0.85, 0.84, 0.78), roughness=0.75, color_var=0.05))
    _link(txt, col)
    txt.parent = root

    # Rear tail boom taper
    bpy.ops.mesh.primitive_cone_add(vertices=12, radius1=0.42, radius2=0.14, depth=2.2,
                                    location=(-2.2, 0.0, 1.02), rotation=(0, -math.pi / 2, 0))
    boom = bpy.context.active_object
    boom.data.materials.append(mat_olive)
    add_ink_outline(boom, 0.012)
    _link(boom, col)
    boom.parent = root

    # Rounded Engine cowling nose
    bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=0.38, depth=0.95, location=(2.05, 0, 0.98), rotation=(0, math.pi / 2, 0))
    nose = bpy.context.active_object
    nose.data.materials.append(mat_nose)
    add_ink_outline(nose, 0.010)
    _link(nose, col)
    nose.parent = root

    bpy.ops.mesh.primitive_uv_sphere_add(segments=20, ring_count=12, radius=0.14, location=(2.58, 0, 0.98))
    hub = bpy.context.active_object
    hub.data.materials.append(mat_strut)
    _link(hub, col)
    hub.parent = root

    # High wing
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.45, 0.0, 2.02))
    wing = bpy.context.active_object
    wing.scale = (1.38, 7.4, 0.14)
    bpy.ops.object.transform_apply(scale=True)
    bpy.ops.object.modifier_add(type="BEVEL")
    wing.modifiers["Bevel"].width = 0.04
    wing.data.materials.append(mat_olive)
    add_ink_outline(wing, 0.012)
    _link(wing, col)
    wing.parent = root

    # Cockpit frame struts
    for sx in (-0.45, 0.45, 1.15):
        for sy in (-0.36, 0.36):
            bpy.ops.mesh.primitive_cylinder_add(vertices=8, radius=0.018, depth=0.95, location=(sx, sy, 1.54))
            cs = bpy.context.active_object
            cs.data.materials.append(mat_strut)
            _link(cs, col)
            cs.parent = root

    # Tail fin + stabilizer
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(-2.95, 0.0, 1.48))
    vfin = bpy.context.active_object
    vfin.scale = (0.72, 0.07, 0.92)
    bpy.ops.object.transform_apply(scale=True)
    vfin.data.materials.append(mat_olive)
    add_ink_outline(vfin, 0.010)
    _link(vfin, col)
    vfin.parent = root

    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(-2.95, 0.0, 1.12))
    hstab = bpy.context.active_object
    hstab.scale = (0.62, 2.1, 0.06)
    bpy.ops.object.transform_apply(scale=True)
    hstab.data.materials.append(mat_olive)
    add_ink_outline(hstab, 0.010)
    _link(hstab, col)
    hstab.parent = root

    # Wing V-struts + Landing Gear WITH Struts (Rule 12)
    for s in (-1.0, 1.0):
        bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=0.024, depth=2.15,
                                            location=(0.55, s * 1.15, 1.38),
                                            rotation=(s * math.radians(52), 0, 0))
        st = bpy.context.active_object
        st.data.materials.append(mat_strut)
        _link(st, col)
        st.parent = root

        # Landing gear strut connecting fuselage to wheel
        bpy.ops.mesh.primitive_cylinder_add(vertices=10, radius=0.024, depth=0.72,
                                            location=(1.15, s * 0.45, 0.56),
                                            rotation=(s * math.radians(-30), 0, 0))
        lg = bpy.context.active_object
        lg.data.materials.append(mat_strut)
        _link(lg, col)
        lg.parent = root

        bpy.ops.mesh.primitive_cylinder_add(vertices=20, radius=0.26, depth=0.14,
                                            location=(1.15, s * 0.65, 0.28),
                                            rotation=(math.pi / 2, 0, 0))
        wheel = bpy.context.active_object
        wheel.data.materials.append(mat_tire)
        add_ink_outline(wheel, 0.008)
        _link(wheel, col)
        wheel.parent = root

    # Spinning Propeller: motion-blurred translucent disc in flight!
    prop_root = bpy.data.objects.new(f"{name}_PropRoot", None)
    prop_root.location = (2.60, 0.0, 0.98)
    col.objects.link(prop_root)
    prop_root.parent = root
    if flying:
        bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=0.82, depth=0.02, location=(0, 0, 0), rotation=(0, math.pi / 2, 0))
        disc = bpy.context.active_object
        disc.data.materials.append(make_prop_blur_mat())
        _link(disc, col)
        disc.parent = prop_root
    else:
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0, 0, 0))
        blade = bpy.context.active_object
        blade.scale = (0.04, 0.14, 1.65)
        bpy.ops.object.transform_apply(scale=True)
        blade.data.materials.append(mat_wood)
        add_ink_outline(blade, 0.005)
        _link(blade, col)
        blade.parent = prop_root

    bazookas = []
    if with_bazookas:
        for s in (-1.0, 1.0):
            for idx, (by, bz) in enumerate([(1.05, 1.25), (1.35, 1.48), (1.65, 1.71)]):
                bz_obj = create_bazooka_tube(f"{name}_Bazooka_{'L' if s > 0 else 'R'}_{idx}",
                                             location=(0.85, s * by, bz), col=col)
                bz_obj.parent = root
                bazookas.append(bz_obj)

    return {"root": root, "prop": prop_root, "bazookas": bazookas}


def create_fighter_plane(name="BlueFighter", location=(0, 0, 0), rotation=(0, 0, 0), col=None):
    col = col or bpy.context.scene.collection
    root = bpy.data.objects.new(name, None)
    root.location = location
    root.rotation_euler = rotation
    col.objects.link(root)

    mat_blue = make_pbr_mat("Mat_FighterBlue", (0.04, 0.10, 0.32), roughness=0.20, metallic=0.82, coat=0.70, bump_strength=0.04, color_var=0.08)
    mat_chrome = make_pbr_mat("Mat_Chrome", (0.72, 0.76, 0.80), roughness=0.16, metallic=0.92, bump_strength=0.02, color_var=0.04)
    mat_blade = make_pbr_mat("Mat_BladeDark", (0.06, 0.07, 0.08), roughness=0.28, metallic=0.72)
    mat_tire = make_pbr_mat("Mat_FighterTire", (0.04, 0.04, 0.05), roughness=0.85)

    bpy.ops.mesh.primitive_cylinder_add(vertices=28, radius=0.60, depth=4.4, location=(0, 0, 1.38), rotation=(0, math.pi / 2, 0))
    fuse = bpy.context.active_object
    fuse.data.materials.append(mat_blue)
    add_ink_outline(fuse, 0.012)
    _link(fuse, col)
    fuse.parent = root

    bpy.ops.mesh.primitive_cone_add(vertices=28, radius1=0.58, radius2=0.06, depth=0.95,
                                    location=(2.68, 0, 1.38), rotation=(0, math.pi / 2, 0))
    spinner = bpy.context.active_object
    spinner.data.materials.append(mat_chrome)
    add_ink_outline(spinner, 0.010)
    _link(spinner, col)
    spinner.parent = root

    prop = bpy.data.objects.new(f"{name}_Prop", None)
    prop.location = (2.48, 0, 1.38)
    col.objects.link(prop)
    prop.parent = root
    for a in (0, 90, 180, 270):
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0, 0, 0))
        b = bpy.context.active_object
        b.scale = (0.05, 0.22, 2.25)
        b.rotation_euler = (math.radians(a + 25), 0, 0)
        bpy.ops.object.transform_apply(scale=True)
        b.data.materials.append(mat_blade)
        add_ink_outline(b, 0.007)
        _link(b, col)
        b.parent = prop

    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.3, 0, 0.96))
    wing = bpy.context.active_object
    wing.scale = (1.6, 7.6, 0.15)
    bpy.ops.object.transform_apply(scale=True)
    wing.data.materials.append(mat_chrome)
    add_ink_outline(wing, 0.012)
    _link(wing, col)
    wing.parent = root

    for s in (-1.0, 1.0):
        bpy.ops.mesh.primitive_cylinder_add(vertices=20, radius=0.36, depth=0.22,
                                            location=(1.05, s * 1.45, 0.36), rotation=(math.pi / 2, 0, 0))
        w = bpy.context.active_object
        w.data.materials.append(mat_tire)
        add_ink_outline(w, 0.008)
        _link(w, col)
        w.parent = root
        bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=0.055, depth=0.80, location=(1.05, s * 1.45, 0.65))
        leg = bpy.context.active_object
        leg.data.materials.append(mat_chrome)
        _link(leg, col)
        leg.parent = root

    return {"root": root, "prop": prop}


def build_hangar_env(col):
    # Rich, warm vintage wood planks (Rule 11)
    mat_plank = make_pbr_mat("Mat_HangarPlank", (0.24, 0.15, 0.07), roughness=0.68, bump_scale=10, bump_strength=0.22, color_var=0.28)
    mat_wall = make_pbr_mat("Mat_HangarWall", (0.14, 0.11, 0.08), roughness=0.80, bump_strength=0.14, color_var=0.16)
    mat_crate = make_pbr_mat("Mat_CrateWood", (0.28, 0.19, 0.09), roughness=0.75, bump_strength=0.16, color_var=0.22)

    for i in range(-14, 15):
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(i * 0.42, 0.0, -0.05))
        p = bpy.context.active_object
        p.scale = (0.395, 10.0, 0.10)
        bpy.ops.object.transform_apply(scale=True)
        p.data.materials.append(mat_plank)
        _link(p, col)

    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 4.5, 4.3))
    header = bpy.context.active_object
    header.scale = (14.0, 0.5, 1.8)
    bpy.ops.object.transform_apply(scale=True)
    header.data.materials.append(mat_wall)
    _link(header, col)

    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.25, 0.85, 0.32))
    crate = bpy.context.active_object
    crate.scale = (0.95, 0.65, 0.64)
    bpy.ops.object.transform_apply(scale=True)
    crate.data.materials.append(mat_crate)
    add_ink_outline(crate, 0.008)
    _link(crate, col)

    bpy.ops.mesh.primitive_cone_add(vertices=24, radius1=0.45, radius2=0.12, depth=0.22, location=(0.35, 1.1, 3.15))
    shade = bpy.context.active_object
    shade.data.materials.append(make_pbr_mat("Mat_LampShade", (0.10, 0.12, 0.10), roughness=0.35, metallic=0.6))
    _link(shade, col)

    # Strong warm golden hangar lamp for dramatic contrast
    l_data = bpy.data.lights.new("HangarWarmLamp", type="AREA")
    l_data.energy = 850.0
    l_data.size = 1.1
    l_data.color = (1.0, 0.78, 0.45)
    lamp = bpy.data.objects.new("HangarWarmLamp", l_data)
    lamp.location = (0.35, 1.1, 2.95)
    col.objects.link(lamp)

    # Soft cool doorway fill
    fill_d = bpy.data.lights.new("HangarFill", type="AREA")
    fill_d.energy = 140.0
    fill_d.size = 2.2
    fill_d.color = (0.85, 0.92, 1.0)
    fill = bpy.data.objects.new("HangarFill", fill_d)
    fill.location = (-2.4, -2.0, 2.1)
    fill.rotation_euler = (math.radians(55), 0, math.radians(-45))
    col.objects.link(fill)

    rng = random.Random(42)
    for t in range(16):
        create_pine_tree(f"HangarPine_{t}", (rng.uniform(-11, 11), rng.uniform(13, 22), 0.0), rng.uniform(4.5, 7.5), col)


def build_airstrip_env(col):
    mat_mud = make_pbr_mat("Mat_MudAirstrip", (0.10, 0.07, 0.05), roughness=0.34, coat=0.55, bump_scale=7, bump_strength=0.34, color_var=0.30)
    bpy.ops.mesh.primitive_plane_add(size=80.0, location=(0, 0, 0))
    ground = bpy.context.active_object
    ground.data.materials.append(mat_mud)
    _link(ground, col)

    sun_d = bpy.data.lights.new("OvercastSun", type="SUN")
    sun_d.energy = 2.5
    sun_d.angle = math.radians(15)
    sun_d.color = (0.90, 0.95, 1.0)
    sun = bpy.data.objects.new("OvercastSun", sun_d)
    sun.rotation_euler = (math.radians(46), 0, math.radians(-30))
    col.objects.link(sun)

    rng = random.Random(7)
    for t in range(22):
        create_pine_tree(f"AirfieldPine_{t}", (rng.uniform(-16, 16), rng.uniform(11, 26), 0.0), rng.uniform(5.0, 9.0), col)


def build_diagram_env(col):
    mat_wall = make_pbr_mat("Mat_DiagramCream", (0.86, 0.84, 0.76), roughness=0.88, bump_strength=0.02, color_var=0.02)
    mat_tank = make_pbr_mat("Mat_DiagTank", (0.72, 0.68, 0.52), roughness=0.72, color_var=0.04)
    mat_dark = make_pbr_mat("Mat_DiagDark", (0.08, 0.08, 0.09), roughness=0.5)
    mat_blue = make_pbr_mat("Mat_DiagBlue", (0.05, 0.24, 0.76), roughness=0.38, color_var=0.03)
    mat_red = make_pbr_mat("Mat_DiagRed", (0.76, 0.08, 0.07), roughness=0.38, color_var=0.03)
    mat_yel = make_pbr_mat("Mat_DiagYellow", (0.92, 0.70, 0.05), roughness=0.38, color_var=0.03)

    bpy.ops.mesh.primitive_plane_add(size=12.0, location=(0, 1.2, 2.0), rotation=(math.pi / 2, 0, 0))
    wall = bpy.context.active_object
    wall.data.materials.append(mat_wall)
    _link(wall, col)

    # Tank hull, turret, cannon barrel, and 5 road wheels (Rule 13)
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.15, 1.12, 2.05))
    dhull = bpy.context.active_object
    dhull.scale = (1.65, 0.10, 0.38)
    bpy.ops.object.transform_apply(scale=True)
    dhull.data.materials.append(mat_tank)
    add_ink_outline(dhull, 0.010)
    _link(dhull, col)

    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.15, 1.12, 2.40))
    dtur = bpy.context.active_object
    dtur.scale = (0.72, 0.10, 0.30)
    bpy.ops.object.transform_apply(scale=True)
    dtur.data.materials.append(mat_tank)
    add_ink_outline(dtur, 0.010)
    _link(dtur, col)

    # Tank cannon pointing left
    bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=0.032, depth=1.1, location=(-0.62, 1.09, 2.42), rotation=(0, math.pi / 2, 0))
    bar = bpy.context.active_object
    bar.data.materials.append(mat_dark)
    _link(bar, col)

    # 5 Road wheels along bottom track
    for wx in (-0.48, -0.18, 0.12, 0.42, 0.72):
        bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=0.11, depth=0.10, location=(wx, 1.09, 1.78), rotation=(math.pi / 2, 0, 0))
        rw = bpy.context.active_object
        rw.data.materials.append(mat_dark)
        _link(rw, col)

    # Thick BLUE FRONT armor highlight
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(-0.72, 1.09, 2.08), rotation=(0, math.radians(-38), 0))
    front_arm = bpy.context.active_object
    front_arm.scale = (0.14, 0.12, 0.46)
    bpy.ops.object.transform_apply(scale=True)
    front_arm.data.materials.append(mat_blue)
    add_ink_outline(front_arm, 0.008)
    _link(front_arm, col)

    # Thin RED TOP armor highlight
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.15, 1.09, 2.58))
    top_arm = bpy.context.active_object
    top_arm.scale = (0.68, 0.12, 0.07)
    bpy.ops.object.transform_apply(scale=True)
    top_arm.data.materials.append(mat_red)
    add_ink_outline(top_arm, 0.008)
    _link(top_arm, col)

    # 3D Text Labels: FRONT and TOP
    for body, loc in [("FRONT", (-0.82, 1.08, 1.62)), ("TOP", (0.72, 1.08, 2.66))]:
        bpy.ops.object.text_add(location=loc, rotation=(math.pi / 2, 0, 0))
        t = bpy.context.active_object
        t.data.body = body
        t.data.size = 0.15
        t.data.extrude = 0.008
        t.data.materials.append(mat_dark)
        _link(t, col)

    # Yellow miniature Piper L-4 diving from upper-right
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.82, 1.08, 2.98), rotation=(0, math.radians(15), 0))
    mini_p = bpy.context.active_object
    mini_p.scale = (0.62, 0.10, 0.16)
    bpy.ops.object.transform_apply(scale=True)
    mini_p.data.materials.append(mat_yel)
    add_ink_outline(mini_p, 0.008)
    _link(mini_p, col)

    l_data = bpy.data.lights.new("StudioKey", type="AREA")
    l_data.energy = 360.0
    l_data.size = 4.5
    l_obj = bpy.data.objects.new("StudioKey", l_data)
    l_obj.location = (0.0, -3.5, 3.0)
    l_obj.rotation_euler = (math.radians(75), 0, 0)
    col.objects.link(l_obj)
