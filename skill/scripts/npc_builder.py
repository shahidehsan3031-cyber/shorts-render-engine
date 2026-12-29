"""Modular Layered NPC Builder v4 for Headless Blender 4.3+.

Architecture: ONE blank, faceless rigged base character + instant modular layer swapping:
- 3D-layered cartoon face decals (determined, laughing, smirk, pointing, stern) flush on -Y head
- Hair layer (brown bangs / black pompadour / none)
- Headgear layer (leather aviator helmet + ear cups + brass goggles / steel Stahlhelm / none)
- Jacket + rounded shoulder/elbow joint spheres + beveled torso + belt/buttons
- Pants/shorts + footwear + gloves
- REAL Blender Cloth-simulated scarf (pinned collar, body collision, woven stiffness + Subsurf)
- Cycles-safe inverted-hull ink outlines (IsCameraRay * (1 - Backfacing))
"""
import math
import bpy
import bmesh
from mathutils import Vector, Euler, Matrix


def make_ink_material(name="Mat_InkOutline", color=(0.012, 0.012, 0.016, 1.0)):
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputMaterial")
    mix = nt.nodes.new("ShaderNodeMixShader")
    geom = nt.nodes.new("ShaderNodeNewGeometry")
    lp = nt.nodes.new("ShaderNodeLightPath")
    inv = nt.nodes.new("ShaderNodeMath")
    inv.operation = "SUBTRACT"
    inv.inputs[0].default_value = 1.0
    mul = nt.nodes.new("ShaderNodeMath")
    mul.operation = "MULTIPLY"

    transp = nt.nodes.new("ShaderNodeBsdfTransparent")
    ink_bsdf = nt.nodes.new("ShaderNodeBsdfDiffuse")
    ink_bsdf.inputs["Color"].default_value = color
    ink_bsdf.inputs["Roughness"].default_value = 1.0

    nt.links.new(geom.outputs["Backfacing"], inv.inputs[1])
    nt.links.new(inv.outputs["Value"], mul.inputs[0])
    nt.links.new(lp.outputs["Is Camera Ray"], mul.inputs[1])
    nt.links.new(mul.outputs["Value"], mix.inputs["Fac"])
    nt.links.new(transp.outputs["BSDF"], mix.inputs[1])
    nt.links.new(ink_bsdf.outputs["BSDF"], mix.inputs[2])
    nt.links.new(mix.outputs["Shader"], out.inputs["Surface"])
    mat.use_backface_culling = True
    return mat


def make_pbr_mat(name, base_color, roughness=0.55, metallic=0.0, coat=0.0,
                 bump_scale=18.0, bump_strength=0.08, sheen=0.0, color_var=0.10):
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = coat
    if "Sheen Weight" in bsdf.inputs:
        bsdf.inputs["Sheen Weight"].default_value = sheen

    tex_coord = nt.nodes.new("ShaderNodeTexCoord")
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = bump_scale
    noise.inputs["Detail"].default_value = 6.0
    noise.inputs["Roughness"].default_value = 0.6
    nt.links.new(tex_coord.outputs["Object"], noise.inputs["Vector"])

    if color_var > 0.0:
        mix_col = nt.nodes.new("ShaderNodeMix")
        mix_col.data_type = "RGBA"
        c = base_color[:3]
        dark_c = (max(0.0, c[0] * (1.0 - color_var)), max(0.0, c[1] * (1.0 - color_var)), max(0.0, c[2] * (1.0 - color_var)), 1.0)
        light_c = (min(1.0, c[0] * (1.0 + color_var)), min(1.0, c[1] * (1.0 + color_var)), min(1.0, c[2] * (1.0 + color_var)), 1.0)
        mix_col.inputs["A"].default_value = dark_c
        mix_col.inputs["B"].default_value = light_c
        nt.links.new(noise.outputs["Fac"], mix_col.inputs["Factor"])
        nt.links.new(mix_col.outputs["Result"], bsdf.inputs["Base Color"])
    else:
        bsdf.inputs["Base Color"].default_value = (*base_color[:3], 1.0)

    if bump_strength > 0.0:
        bump = nt.nodes.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value = bump_strength
        bump.inputs["Distance"].default_value = 0.006
        nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
        nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def add_ink_outline(obj, thickness=0.010):
    if obj.type != "MESH":
        return
    ink = make_ink_material()
    if len(obj.data.materials) == 0:
        obj.data.materials.append(make_pbr_mat("Mat_DefaultWhite", (0.92, 0.90, 0.86), 0.7))
    ink_idx = len(obj.data.materials)
    obj.data.materials.append(ink)

    mod = obj.modifiers.new(name="InkOutline", type="SOLIDIFY")
    mod.thickness = -thickness
    mod.offset = 1.0
    mod.use_flip_normals = True
    mod.material_offset = ink_idx
    mod.use_rim = False


def _link(obj, col):
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    col.objects.link(obj)


def _parent_to_bone(obj, arm_obj, bone_name):
    pb = arm_obj.pose.bones[bone_name]
    obj.parent = arm_obj
    obj.parent_type = "BONE"
    obj.parent_bone = bone_name
    tail_mat = arm_obj.matrix_world @ pb.matrix @ Matrix.Translation((0.0, pb.length, 0.0))
    obj.matrix_parent_inverse = tail_mat.inverted()


def _create_capsule(name, radius, length, loc, rot=(0, 0, 0), mat=None, col=None, segments=18):
    bpy.ops.mesh.primitive_cylinder_add(vertices=segments, radius=radius, depth=length, location=loc, rotation=rot)
    obj = bpy.context.active_object
    obj.name = name
    for p in obj.data.polygons:
        p.use_smooth = True
    if mat:
        obj.data.materials.append(mat)
    if col:
        _link(obj, col)
    return obj


def build_face_layer_3d(name, arm, col, expression="determined"):
    """Rule 15: Resolution-independent 3D-layered cartoon face decals on the -Y front of the blank head sphere."""
    rz = arm.rotation_euler.z
    def wp(pt):
        return arm.matrix_world @ Vector(pt)

    mat_ink = make_pbr_mat("Mat_FaceInk", (0.015, 0.015, 0.02), roughness=0.9, bump_strength=0.0, color_var=0.0)
    mat_white = make_pbr_mat("Mat_FaceWhite", (0.98, 0.98, 0.98), roughness=0.4, bump_strength=0.0, color_var=0.0)
    mat_tongue = make_pbr_mat("Mat_FaceTongue", (0.72, 0.12, 0.15), roughness=0.6, bump_strength=0.0, color_var=0.0)

    def add_dot(x, z, rx, rz_s, mat=mat_ink, y_off=-0.250):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=10, radius=1.0, location=wp((x, y_off, z)))
        o = bpy.context.active_object
        o.scale = (rx, 0.016, rz_s)
        o.rotation_euler = (0, 0, rz)
        bpy.ops.object.transform_apply(scale=True)
        o.data.materials.append(mat)
        _link(o, col)
        _parent_to_bone(o, arm, "head")
        return o

    def add_bar(x, z, length, thick, tilt_deg, mat=mat_ink, y_off=-0.250):
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=wp((x, y_off, z)))
        o = bpy.context.active_object
        o.scale = (length, 0.018, thick)
        o.rotation_euler = (0, math.radians(tilt_deg), rz)
        bpy.ops.object.transform_apply(scale=True)
        o.data.materials.append(mat)
        _link(o, col)
        _parent_to_bone(o, arm, "head")
        return o

    if expression == "determined":
        add_dot(-0.068, 1.385, 0.022, 0.028)
        add_dot( 0.068, 1.385, 0.022, 0.028)
        add_dot(-0.062, 1.395, 0.008, 0.009, mat_white, -0.262)
        add_dot( 0.074, 1.395, 0.008, 0.009, mat_white, -0.262)
        add_bar(-0.072, 1.430, 0.085, 0.016, -18)
        add_bar( 0.072, 1.430, 0.085, 0.016,  18)
        add_dot( 0.008, 1.295, 0.058, 0.026, mat_ink, -0.242)
        add_dot( 0.008, 1.298, 0.042, 0.011, mat_white, -0.254)

    elif expression == "laughing":
        add_bar(-0.080, 1.395, 0.045, 0.014,  28)
        add_bar(-0.050, 1.395, 0.045, 0.014, -28)
        add_bar( 0.050, 1.395, 0.045, 0.014,  28)
        add_bar( 0.080, 1.395, 0.045, 0.014, -28)
        add_bar(-0.065, 1.445, 0.075, 0.014,  10)
        add_bar( 0.065, 1.445, 0.075, 0.014, -10)
        add_dot( 0.0, 1.300, 0.078, 0.048, mat_ink, -0.240)
        add_bar( 0.0, 1.335, 0.135, 0.014, 0, mat_white, -0.252)
        add_dot( 0.0, 1.275, 0.048, 0.020, mat_tongue, -0.254)

    elif expression == "smirk":
        add_dot(-0.065, 1.385, 0.020, 0.025)
        add_dot( 0.065, 1.385, 0.020, 0.025)
        add_dot(-0.060, 1.395, 0.007, 0.008, mat_white, -0.262)
        add_dot( 0.070, 1.395, 0.007, 0.008, mat_white, -0.262)
        add_bar(-0.068, 1.428, 0.075, 0.014, -8)
        add_bar( 0.068, 1.434, 0.075, 0.014,  14)
        add_bar( 0.015, 1.300, 0.085, 0.015,  14, mat_ink, -0.244)

    else:  # pointing / confident grin
        add_dot(-0.062, 1.385, 0.020, 0.025)
        add_dot( 0.062, 1.385, 0.020, 0.025)
        add_dot(-0.056, 1.395, 0.007, 0.008, mat_white, -0.262)
        add_dot( 0.068, 1.395, 0.007, 0.008, mat_white, -0.262)
        add_bar(-0.065, 1.428, 0.072, 0.014,  8)
        add_bar( 0.065, 1.428, 0.072, 0.014, -8)
        add_dot( 0.012, 1.302, 0.058, 0.028, mat_ink, -0.242)
        add_dot( 0.012, 1.308, 0.044, 0.012, mat_white, -0.254)


def create_base_npc(name="NPC_Base", location=(0, 0, 0), rotation_z=0.0, collection=None):
    """ONE blank, faceless, rigged base human character (~1.65m tall)."""
    col = collection or bpy.context.scene.collection
    npc_col = bpy.data.collections.new(name)
    col.children.link(npc_col)

    arm_data = bpy.data.armatures.new(f"{name}_ArmData")
    arm_obj = bpy.data.objects.new(f"{name}_Rig", arm_data)
    npc_col.objects.link(arm_obj)
    arm_obj.location = location
    arm_obj.rotation_euler = (0.0, 0.0, rotation_z)

    bpy.context.view_layer.objects.active = arm_obj
    bpy.ops.object.mode_set(mode="EDIT")
    eb = arm_data.edit_bones

    def add_bone(bname, head, tail, parent_name=None):
        b = eb.new(bname)
        b.head = Vector(head)
        b.tail = Vector(tail)
        if parent_name:
            b.parent = eb[parent_name]
        return b

    add_bone("root", (0, 0, 0.0), (0, 0, 0.15))
    add_bone("pelvis", (0, 0, 0.56), (0, 0, 0.70), "root")
    add_bone("spine", (0, 0, 0.70), (0, 0, 0.96), "pelvis")
    add_bone("chest", (0, 0, 0.96), (0, 0, 1.12), "spine")
    add_bone("neck", (0, 0, 1.12), (0, 0, 1.18), "chest")
    add_bone("head", (0, 0, 1.18), (0, 0, 1.66), "neck")

    for side, s in [("L", 1.0), ("R", -1.0)]:
        add_bone(f"upper_arm.{side}", (s * 0.18, 0, 1.03), (s * 0.24, 0, 0.80), "chest")
        add_bone(f"forearm.{side}", (s * 0.24, 0, 0.80), (s * 0.25, -0.04, 0.58), f"upper_arm.{side}")
        add_bone(f"hand.{side}", (s * 0.25, -0.04, 0.58), (s * 0.25, -0.06, 0.49), f"forearm.{side}")
        add_bone(f"thigh.{side}", (s * 0.085, 0, 0.56), (s * 0.09, 0, 0.28), "pelvis")
        add_bone(f"shin.{side}", (s * 0.09, 0, 0.28), (s * 0.09, 0, 0.05), f"thigh.{side}")
        add_bone(f"foot.{side}", (s * 0.09, 0, 0.05), (s * 0.09, -0.14, 0.02), f"shin.{side}")

    bpy.ops.object.mode_set(mode="OBJECT")
    bpy.context.view_layer.update()

    mat_blank_skin = make_pbr_mat(f"{name}_BlankSkin", (0.94, 0.92, 0.88), roughness=0.65, bump_strength=0.02, color_var=0.02)
    mat_stick_leg = make_pbr_mat(f"{name}_StickLimb", (0.04, 0.04, 0.05), roughness=0.5, bump_strength=0.02, color_var=0.02)

    parts = {}

    def world_pt(local_pt):
        return arm_obj.matrix_world @ Vector(local_pt)

    bpy.ops.mesh.primitive_uv_sphere_add(segments=36, ring_count=24, radius=0.265, location=world_pt((0, 0, 1.40)))
    head = bpy.context.active_object
    head.name = f"{name}_BaseHead"
    head.scale = (1.02, 0.96, 1.04)
    head.rotation_euler = (0, 0, rotation_z)
    bpy.ops.object.transform_apply(scale=True)
    for p in head.data.polygons:
        p.use_smooth = True
    head.data.materials.append(mat_blank_skin)
    add_ink_outline(head, thickness=0.011)
    _link(head, npc_col)
    _parent_to_bone(head, arm_obj, "head")
    parts["head"] = head

    bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=0.145, depth=0.45, location=world_pt((0, 0, 0.87)))
    torso = bpy.context.active_object
    torso.scale = (1.15, 0.78, 1.0)
    torso.rotation_euler = (0, 0, rotation_z)
    bpy.ops.object.transform_apply(scale=True)
    for p in torso.data.polygons:
        p.use_smooth = True
    torso.data.materials.append(mat_blank_skin)
    _link(torso, npc_col)
    _parent_to_bone(torso, arm_obj, "spine")
    parts["torso"] = torso

    neck = _create_capsule(f"{name}_BaseNeck", 0.072, 0.14, world_pt((0, 0, 1.13)), (0, 0, rotation_z), mat_blank_skin, npc_col)
    _parent_to_bone(neck, arm_obj, "neck")
    parts["neck"] = neck

    for side, s in [("L", 1.0), ("R", -1.0)]:
        ua = _create_capsule(f"{name}_BaseUpperArm_{side}", 0.038, 0.24, world_pt((s * 0.21, 0, 0.92)), (0, s * 0.22, rotation_z), mat_blank_skin, npc_col)
        _parent_to_bone(ua, arm_obj, f"upper_arm.{side}")
        fa = _create_capsule(f"{name}_BaseForearm_{side}", 0.034, 0.22, world_pt((s * 0.24, -0.02, 0.69)), (0.14, 0, rotation_z), mat_blank_skin, npc_col)
        _parent_to_bone(fa, arm_obj, f"forearm.{side}")
        bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=12, radius=0.056, location=world_pt((s * 0.25, -0.05, 0.54)))
        hd = bpy.context.active_object
        hd.data.materials.append(mat_blank_skin)
        add_ink_outline(hd, 0.006)
        _link(hd, npc_col)
        _parent_to_bone(hd, arm_obj, f"hand.{side}")

        th = _create_capsule(f"{name}_BaseThigh_{side}", 0.026, 0.30, world_pt((s * 0.088, 0, 0.42)), (0, 0, rotation_z), mat_stick_leg, npc_col)
        _parent_to_bone(th, arm_obj, f"thigh.{side}")
        sh = _create_capsule(f"{name}_BaseShin_{side}", 0.022, 0.25, world_pt((s * 0.09, 0, 0.16)), (0, 0, rotation_z), mat_stick_leg, npc_col)
        _parent_to_bone(sh, arm_obj, f"shin.{side}")

        parts[f"upper_arm_{side}"] = ua
        parts[f"forearm_{side}"] = fa
        parts[f"hand_{side}"] = hd
        parts[f"thigh_{side}"] = th
        parts[f"shin_{side}"] = sh

    return {"name": name, "collection": npc_col, "armature": arm_obj, "parts": parts, "layers": {}}


def apply_npc_layers(npc, preset="charlie", expression_override=None):
    name = npc["name"]
    arm = npc["armature"]
    col = npc["collection"]
    rz = arm.rotation_euler.z

    def world_pt(local_pt):
        return arm.matrix_world @ Vector(local_pt)

    PRESETS = {
        "charlie": {
            "expression": "determined",
            "jacket_col": (0.42, 0.24, 0.06),
            "pants_col": (0.18, 0.18, 0.09),
            "scarf_col": (0.88, 0.85, 0.76),
            "glove_col": (0.68, 0.60, 0.48),
            "shoe_col": (0.07, 0.05, 0.04),
            "hair_style": "bangs_brown",
            "headgear": "aviator_helmet",
            "double_breasted": False,
        },
        "captain": {
            "expression": "laughing",
            "jacket_col": (0.04, 0.11, 0.30),
            "pants_col": (0.04, 0.10, 0.26),
            "scarf_col": (0.50, 0.68, 0.88),
            "glove_col": (0.90, 0.90, 0.92),
            "shoe_col": (0.05, 0.05, 0.06),
            "hair_style": "pompadour_black",
            "headgear": "none",
            "double_breasted": True,
        },
        "tanker": {
            "expression": "stern",
            "jacket_col": (0.12, 0.14, 0.13),
            "pants_col": (0.10, 0.12, 0.11),
            "scarf_col": (0.22, 0.22, 0.24),
            "glove_col": (0.08, 0.08, 0.08),
            "shoe_col": (0.04, 0.04, 0.04),
            "hair_style": "none",
            "headgear": "stahlhelm",
            "double_breasted": False,
        },
    }
    cfg = PRESETS[preset]
    expr = expression_override or cfg["expression"]

    # LAYER 1: 3D-Layered Face Decal
    build_face_layer_3d(name, arm, col, expr)

    # LAYER 2: Jacket + Shoulder/Elbow Spheres + Belt
    mat_jacket = make_pbr_mat(f"{name}_MatJacket", cfg["jacket_col"], roughness=0.70, bump_scale=28.0, bump_strength=0.12, sheen=0.45, color_var=0.12)
    mat_belt = make_pbr_mat(f"{name}_MatBelt", (0.10, 0.06, 0.03), roughness=0.42, bump_strength=0.06)
    mat_brass = make_pbr_mat(f"{name}_MatBrass", (0.78, 0.58, 0.14), roughness=0.25, metallic=0.92, bump_strength=0.02, color_var=0.04)

    bpy.ops.mesh.primitive_cylinder_add(vertices=28, radius=0.168, depth=0.45, location=world_pt((0, 0, 0.87)))
    jacket = bpy.context.active_object
    jacket.scale = (1.16, 0.80, 1.0)
    jacket.rotation_euler = (0, 0, rz)
    bpy.ops.object.transform_apply(scale=True)
    bpy.ops.object.modifier_add(type="BEVEL")
    jacket.modifiers["Bevel"].width = 0.032
    jacket.modifiers["Bevel"].segments = 3
    for p in jacket.data.polygons:
        p.use_smooth = True
    jacket.data.materials.append(mat_jacket)
    add_ink_outline(jacket, 0.009)
    _link(jacket, col)
    _parent_to_bone(jacket, arm, "spine")
    jacket.modifiers.new(name="JacketCollision", type="COLLISION")
    jacket.collision.thickness_outer = 0.015
    npc["layers"]["jacket"] = jacket

    bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=0.175, depth=0.055, location=world_pt((0, 0, 0.67)))
    belt = bpy.context.active_object
    belt.scale = (1.16, 0.82, 1.0)
    belt.rotation_euler = (0, 0, rz)
    bpy.ops.object.transform_apply(scale=True)
    belt.data.materials.append(mat_belt)
    add_ink_outline(belt, 0.005)
    _link(belt, col)
    _parent_to_bone(belt, arm, "pelvis")

    bpy.ops.mesh.primitive_cube_add(size=0.062, location=world_pt((0, -0.150, 0.67)))
    buckle = bpy.context.active_object
    buckle.scale = (1.1, 0.35, 0.85)
    buckle.rotation_euler = (0, 0, rz)
    buckle.data.materials.append(mat_brass)
    _link(buckle, col)
    _parent_to_bone(buckle, arm, "pelvis")

    if cfg["double_breasted"]:
        for bx in (-0.055, 0.055):
            for bz in (0.76, 0.86, 0.96):
                bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=8, radius=0.016, location=world_pt((bx, -0.145, bz)))
                btn = bpy.context.active_object
                btn.data.materials.append(mat_brass)
                _link(btn, col)
                _parent_to_bone(btn, arm, "spine")

    for side, s in [("L", 1.0), ("R", -1.0)]:
        bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=12, radius=0.064, location=world_pt((s * 0.18, 0, 1.02)))
        sh_cap = bpy.context.active_object
        sh_cap.data.materials.append(mat_jacket)
        add_ink_outline(sh_cap, 0.006)
        _link(sh_cap, col)
        _parent_to_bone(sh_cap, arm, f"upper_arm.{side}")

        bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=12, radius=0.054, location=world_pt((s * 0.24, 0, 0.80)))
        el_cap = bpy.context.active_object
        el_cap.data.materials.append(mat_jacket)
        add_ink_outline(el_cap, 0.006)
        _link(el_cap, col)
        _parent_to_bone(el_cap, arm, f"forearm.{side}")

        sl1 = _create_capsule(f"{name}_Layer_SleeveU_{side}", 0.056, 0.23, world_pt((s * 0.21, 0, 0.91)), (0, s * 0.22, rz), mat_jacket, col)
        add_ink_outline(sl1, 0.006)
        _parent_to_bone(sl1, arm, f"upper_arm.{side}")
        sl2 = _create_capsule(f"{name}_Layer_SleeveF_{side}", 0.048, 0.21, world_pt((s * 0.245, -0.02, 0.69)), (0.14, 0, rz), mat_jacket, col)
        add_ink_outline(sl2, 0.006)
        _parent_to_bone(sl2, arm, f"forearm.{side}")
        npc["parts"][f"hand_{side}"].data.materials[0] = make_pbr_mat(f"{name}_MatGlove", cfg["glove_col"], roughness=0.55)

    # LAYER 3: Pants / Shorts
    mat_pants = make_pbr_mat(f"{name}_MatPants", cfg["pants_col"], roughness=0.78, bump_scale=30.0, bump_strength=0.10, sheen=0.35)
    for side, s in [("L", 1.0), ("R", -1.0)]:
        leg_p = _create_capsule(f"{name}_Layer_Shorts_{side}", 0.082, 0.23, world_pt((s * 0.088, 0, 0.54)), (0, 0, rz), mat_pants, col)
        add_ink_outline(leg_p, 0.007)
        _parent_to_bone(leg_p, arm, f"thigh.{side}")

    # LAYER 4: Footwear
    mat_shoe = make_pbr_mat(f"{name}_MatShoe", cfg["shoe_col"], roughness=0.45, bump_strength=0.06)
    for side, s in [("L", 1.0), ("R", -1.0)]:
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=world_pt((s * 0.09, -0.05, 0.045)))
        shoe = bpy.context.active_object
        shoe.scale = (0.095, 0.19, 0.075)
        shoe.rotation_euler = (0, 0, rz)
        bpy.ops.object.transform_apply(scale=True)
        bpy.ops.object.modifier_add(type="BEVEL")
        shoe.modifiers["Bevel"].width = 0.022
        shoe.modifiers["Bevel"].segments = 3
        shoe.data.materials.append(mat_shoe)
        add_ink_outline(shoe, 0.005)
        _link(shoe, col)
        _parent_to_bone(shoe, arm, f"foot.{side}")

    # LAYER 5: Hair
    if cfg["hair_style"] == "bangs_brown":
        mat_hair = make_pbr_mat(f"{name}_MatHairBrown", (0.30, 0.10, 0.03), roughness=0.55, bump_strength=0.06)
        for i, bx in enumerate((-0.085, -0.028, 0.028, 0.085)):
            bpy.ops.mesh.primitive_cone_add(vertices=12, radius1=0.034, radius2=0.008, depth=0.13,
                                            location=world_pt((bx, -0.23, 1.50)))
            lock = bpy.context.active_object
            lock.rotation_euler = (math.radians(170), math.radians((i - 1.5) * 10), rz)
            lock.data.materials.append(mat_hair)
            add_ink_outline(lock, 0.005)
            _link(lock, col)
            _parent_to_bone(lock, arm, "head")
    elif cfg["hair_style"] == "pompadour_black":
        mat_hair = make_pbr_mat(f"{name}_MatHairBlack", (0.02, 0.02, 0.03), roughness=0.36, coat=0.25, color_var=0.02)
        bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=16, radius=0.285, location=world_pt((0, 0.03, 1.51)))
        hair = bpy.context.active_object
        hair.scale = (1.06, 1.04, 0.76)
        hair.rotation_euler = (0, 0, rz)
        bpy.ops.object.transform_apply(scale=True)
        for p in hair.data.polygons:
            p.use_smooth = True
        hair.data.materials.append(mat_hair)
        add_ink_outline(hair, 0.009)
        _link(hair, col)
        _parent_to_bone(hair, arm, "head")

    # LAYER 6: Headgear
    if cfg["headgear"] == "aviator_helmet":
        mat_leather = make_pbr_mat(f"{name}_MatLeather", (0.14, 0.06, 0.02), roughness=0.38, coat=0.25, bump_scale=38.0, bump_strength=0.12)
        mat_glass = make_pbr_mat(f"{name}_MatGoggleGlass", (0.12, 0.06, 0.04), roughness=0.06, metallic=0.15, coat=0.92, bump_strength=0.0)
        mat_strap = make_pbr_mat(f"{name}_MatStrap", (0.04, 0.03, 0.03), roughness=0.6)

        bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=20, radius=0.288, location=world_pt((0, 0.03, 1.44)))
        helm = bpy.context.active_object
        helm.scale = (1.04, 1.02, 0.96)
        helm.rotation_euler = (0, 0, rz)
        bpy.ops.object.transform_apply(scale=True)
        bm = bmesh.new()
        bm.from_mesh(helm.data)
        to_del = [v for v in bm.verts if v.co.y < -0.06 and v.co.z < 0.165 and abs(v.co.x) < 0.24]
        bmesh.ops.delete(bm, geom=to_del, context="VERTS")
        bm.to_mesh(helm.data)
        bm.free()
        for p in helm.data.polygons:
            p.use_smooth = True
        helm.data.materials.append(mat_leather)
        add_ink_outline(helm, 0.010)
        _link(helm, col)
        _parent_to_bone(helm, arm, "head")

        for s in (-1.0, 1.0):
            bpy.ops.mesh.primitive_cylinder_add(vertices=20, radius=0.085, depth=0.04,
                                                location=world_pt((s * 0.285, 0.01, 1.38)),
                                                rotation=(0, math.pi / 2.0, rz))
            cup = bpy.context.active_object
            cup.data.materials.append(mat_leather)
            add_ink_outline(cup, 0.005)
            _link(cup, col)
            _parent_to_bone(cup, arm, "head")

            bpy.ops.mesh.primitive_torus_add(major_radius=0.062, minor_radius=0.012,
                                             location=world_pt((s * 0.305, 0.01, 1.38)),
                                             rotation=(0, math.pi / 2.0, rz))
            ring = bpy.context.active_object
            ring.data.materials.append(mat_brass)
            _link(ring, col)
            _parent_to_bone(ring, arm, "head")

        for s in (-1.0, 1.0):
            bpy.ops.mesh.primitive_torus_add(major_radius=0.078, minor_radius=0.022,
                                             location=world_pt((s * 0.095, -0.255, 1.56)),
                                             rotation=(math.radians(72), 0, rz))
            g_rim = bpy.context.active_object
            g_rim.data.materials.append(mat_brass)
            add_ink_outline(g_rim, 0.005)
            _link(g_rim, col)
            _parent_to_bone(g_rim, arm, "head")

            bpy.ops.mesh.primitive_cylinder_add(vertices=20, radius=0.072, depth=0.015,
                                                location=world_pt((s * 0.095, -0.252, 1.56)),
                                                rotation=(math.radians(72), 0, rz))
            lens = bpy.context.active_object
            lens.data.materials.append(mat_glass)
            _link(lens, col)
            _parent_to_bone(lens, arm, "head")

        bpy.ops.mesh.primitive_torus_add(major_radius=0.295, minor_radius=0.016,
                                         location=world_pt((0, 0.02, 1.54)),
                                         rotation=(math.radians(-10), 0, rz))
        strap = bpy.context.active_object
        strap.data.materials.append(mat_strap)
        _link(strap, col)
        _parent_to_bone(strap, arm, "head")

    elif cfg["headgear"] == "stahlhelm":
        mat_steel = make_pbr_mat(f"{name}_MatSteelHelm", (0.12, 0.14, 0.13), roughness=0.45, metallic=0.65)
        bpy.ops.mesh.primitive_uv_sphere_add(segments=28, ring_count=16, radius=0.295, location=world_pt((0, 0.01, 1.50)))
        sh = bpy.context.active_object
        sh.scale = (1.06, 1.12, 0.72)
        sh.rotation_euler = (0, 0, rz)
        bpy.ops.object.transform_apply(scale=True)
        sh.data.materials.append(mat_steel)
        add_ink_outline(sh, 0.009)
        _link(sh, col)
        _parent_to_bone(sh, arm, "head")

    # LAYER 7: Smooth Woven Cloth-Simulated Scarf
    mat_scarf = make_pbr_mat(f"{name}_MatScarf", cfg["scarf_col"], roughness=0.80, bump_scale=50.0, bump_strength=0.08, sheen=0.75)

    bpy.ops.mesh.primitive_torus_add(major_radius=0.135, minor_radius=0.044,
                                     location=world_pt((0, 0, 1.10)),
                                     rotation=(0, 0, rz))
    collar = bpy.context.active_object
    collar.data.materials.append(mat_scarf)
    add_ink_outline(collar, 0.005)
    _link(collar, col)
    _parent_to_bone(collar, arm, "neck")

    bpy.ops.mesh.primitive_grid_add(x_subdivisions=6, y_subdivisions=14, size=1.0,
                                    location=world_pt((0.06, -0.22, 0.87)))
    scarf = bpy.context.active_object
    scarf.name = f"{name}_Layer_ScarfTail"
    scarf.scale = (0.14, 0.44, 1.0)
    scarf.rotation_euler = (math.radians(80), 0, rz)
    bpy.ops.object.transform_apply(scale=True)
    for p in scarf.data.polygons:
        p.use_smooth = True
    scarf.data.materials.append(mat_scarf)
    _link(scarf, col)
    _parent_to_bone(scarf, arm, "chest")

    vg = scarf.vertex_groups.new(name="Pin")
    top_z = max(v.co.z for v in scarf.data.vertices)
    pin_verts = [v.index for v in scarf.data.vertices if v.co.z >= top_z - 0.07]
    vg.add(pin_verts, 1.0, "REPLACE")

def set_bone_rot(arm, bone_name, euler_deg, frame=None):
    pb = arm.pose.bones[bone_name]
    pb.rotation_mode = "XYZ"
    pb.rotation_euler = Euler([math.radians(a) for a in euler_deg], "XYZ")
    if frame is not None:
        pb.keyframe_insert(data_path="rotation_euler", frame=frame)


def animate_breathing_idle(arm, start_f, end_f, step=12, amp=1.0):
    for f in range(start_f, end_f + 1, step):
        phase = (f - start_f) * 0.14
        set_bone_rot(arm, "spine", (math.sin(phase) * 2.0 * amp, math.cos(phase * 0.5) * 1.5 * amp, 0), f)
        set_bone_rot(arm, "chest", (math.sin(phase + 0.4) * 2.2 * amp, 0, math.sin(phase * 0.7) * 1.8 * amp), f)
        set_bone_rot(arm, "head", (math.sin(phase * 0.8) * 3.0 * amp, math.cos(phase * 0.6) * 2.5 * amp, math.sin(phase * 0.5) * 3.5 * amp), f)


def animate_laughing_captain(arm, start_f, end_f):
    for f in range(start_f, end_f + 1, 6):
        t = (f - start_f) * 0.55
        heave = math.sin(t)
        set_bone_rot(arm, "spine", (-5.0 + heave * 4.0, math.sin(t * 0.5) * 2.5, 0), f)
        set_bone_rot(arm, "chest", (-3.0 + heave * 3.5, 0, 0), f)
        set_bone_rot(arm, "head", (-8.0 + heave * 6.0, 0, math.sin(t * 0.4) * 5.0), f)
        set_bone_rot(arm, "upper_arm.L", (8.0 + heave * 5.0, 0, 14.0), f)
        set_bone_rot(arm, "upper_arm.R", (8.0 + heave * 5.0, 0, -14.0), f)
        set_bone_rot(arm, "forearm.L", (-36.0 + heave * 6.0, 0, 0), f)
        set_bone_rot(arm, "forearm.R", (-36.0 + heave * 6.0, 0, 0), f)
