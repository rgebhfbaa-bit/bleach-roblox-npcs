import os
import sys
import math
import json
import bpy
import bmesh
from mathutils import Vector, Euler, Matrix

OUT_DIR = "/home/antigravity/bleach_roblox_npcs"
GLB_DIR = os.path.join(OUT_DIR, "models", "glb")
OBJ_DIR = os.path.join(OUT_DIR, "models", "obj")
BLEND_DIR = os.path.join(OUT_DIR, "models", "blend")
RENDER_DIR = os.path.join(OUT_DIR, "renders")

for d in (GLB_DIR, OBJ_DIR, BLEND_DIR, RENDER_DIR):
    os.makedirs(d, exist_ok=True)


def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def get_mat(name, color, metallic=0.0, roughness=0.55, emission=None, emission_strength=0.0):
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = (*color, 1.0)
        bsdf.inputs["Metallic"].default_value = metallic
        bsdf.inputs["Roughness"].default_value = roughness
        if emission is not None and emission_strength > 0:
            bsdf.inputs["Emission Color"].default_value = (*emission, 1.0)
            bsdf.inputs["Emission Strength"].default_value = emission_strength
    return mat


def make_palette():
    return {
        "skin_light": get_mat("SkinLight", (0.93, 0.78, 0.65), roughness=0.65),
        "skin_tan": get_mat("SkinTan", (0.82, 0.62, 0.47), roughness=0.65),
        "skin_pale": get_mat("SkinPale", (0.95, 0.89, 0.86), roughness=0.6),
        "black_cloth": get_mat("BlackCloth", (0.045, 0.048, 0.058), roughness=0.78),
        "charcoal": get_mat("Charcoal", (0.11, 0.12, 0.14), roughness=0.72),
        "slate_indigo": get_mat("SlateIndigo", (0.08, 0.10, 0.17), roughness=0.7),
        "white_cloth": get_mat("WhiteCloth", (0.91, 0.92, 0.95), roughness=0.68),
        "cream": get_mat("Cream", (0.89, 0.86, 0.78), roughness=0.72),
        "bone": get_mat("Bone", (0.94, 0.91, 0.85), roughness=0.42),
        "obsidian": get_mat("Obsidian", (0.025, 0.025, 0.032), roughness=0.35),
        "crimson": get_mat("Crimson", (0.68, 0.07, 0.09), roughness=0.52),
        "dark_red": get_mat("DarkRed", (0.42, 0.04, 0.05), roughness=0.6),
        "gold": get_mat("Gold", (0.86, 0.67, 0.18), metallic=0.88, roughness=0.26),
        "bronze": get_mat("Bronze", (0.58, 0.39, 0.16), metallic=0.82, roughness=0.34),
        "steel": get_mat("Steel", (0.76, 0.79, 0.84), metallic=0.92, roughness=0.20),
        "dark_steel": get_mat("DarkSteel", (0.18, 0.20, 0.24), metallic=0.90, roughness=0.26),
        "wood_dark": get_mat("WoodDark", (0.24, 0.14, 0.08), roughness=0.72),
        "wood_light": get_mat("WoodLight", (0.58, 0.40, 0.22), roughness=0.68),
        "bamboo": get_mat("Bamboo", (0.48, 0.44, 0.24), roughness=0.62),
        "forest_green": get_mat("ForestGreen", (0.09, 0.28, 0.19), roughness=0.76),
        "olive": get_mat("Olive", (0.14, 0.22, 0.16), roughness=0.76),
        "quincy_blue": get_mat("QuincyBlue", (0.09, 0.36, 0.78), roughness=0.45),
        "hair_black": get_mat("HairBlack", (0.05, 0.055, 0.07), roughness=0.65),
        "hair_silver": get_mat("HairSilver", (0.82, 0.84, 0.89), roughness=0.48),
        "hair_auburn": get_mat("HairAuburn", (0.58, 0.20, 0.09), roughness=0.58),
        "hair_navy": get_mat("HairNavy", (0.06, 0.10, 0.24), roughness=0.58),
        "hair_gold": get_mat("HairGold", (0.85, 0.65, 0.16), roughness=0.52),
        "eye_dark": get_mat("EyeDark", (0.03, 0.03, 0.04), roughness=0.2),
        "glow_red": get_mat("GlowRed", (1.0, 0.12, 0.10), emission=(1.0, 0.10, 0.08), emission_strength=6.5, roughness=0.15),
        "glow_amber": get_mat("GlowAmber", (1.0, 0.68, 0.12), emission=(1.0, 0.62, 0.10), emission_strength=5.5, roughness=0.15),
        "glow_cyan": get_mat("GlowCyan", (0.18, 0.85, 1.0), emission=(0.18, 0.85, 1.0), emission_strength=6.0, roughness=0.15),
        "glow_gold": get_mat("GlowGold", (1.0, 0.82, 0.20), emission=(1.0, 0.78, 0.16), emission_strength=5.5, roughness=0.15),
        "jade": get_mat("Jade", (0.15, 0.68, 0.45), roughness=0.35),
        "teal_wrap": get_mat("TealWrap", (0.08, 0.40, 0.44), roughness=0.65),
        "void_black": get_mat("VoidBlack", (0.01, 0.01, 0.012), roughness=0.9),
    }


def link_obj(obj, parent=None):
    if obj.name not in bpy.context.scene.collection.objects:
        bpy.context.scene.collection.objects.link(obj)
    if parent is not None:
        obj.parent = parent
    return obj


def assign_mat(obj, mat):
    if obj.data.materials:
        obj.data.materials[0] = mat
    else:
        obj.data.materials.append(mat)


def add_box(name, size, loc, mat, rot=(0, 0, 0), bevel=0.04, parent=None):
    mesh = bpy.data.meshes.new(name + "_mesh")
    obj = bpy.data.objects.new(name, mesh)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=size, verts=bm.verts)
    if bevel > 0:
        bmesh.ops.bevel(
            bm,
            geom=list(bm.edges),
            offset=min(bevel, min(size) * 0.28),
            segments=2,
            affect='EDGES',
            clamp_overlap=True,
        )
    bm.to_mesh(mesh)
    bm.free()
    obj.location = loc
    obj.rotation_euler = rot
    assign_mat(obj, mat)
    return link_obj(obj, parent)


def add_cyl(name, radius, depth, loc, mat, rot=(0, 0, 0), verts=16, r_top=None, parent=None):
    mesh = bpy.data.meshes.new(name + "_mesh")
    obj = bpy.data.objects.new(name, mesh)
    bm = bmesh.new()
    if r_top is None:
        r_top = radius
    bmesh.ops.create_cone(
        bm,
        cap_ends=True,
        cap_tris=False,
        segments=verts,
        radius1=radius,
        radius2=r_top,
        depth=depth,
    )
    bm.to_mesh(mesh)
    bm.free()
    for p in mesh.polygons:
        p.use_smooth = True
    obj.location = loc
    obj.rotation_euler = rot
    assign_mat(obj, mat)
    return link_obj(obj, parent)


def add_sphere(name, radius, loc, mat, scale=(1, 1, 1), rot=(0, 0, 0), segments=14, rings=10, parent=None):
    mesh = bpy.data.meshes.new(name + "_mesh")
    obj = bpy.data.objects.new(name, mesh)
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=segments, v_segments=rings, radius=radius)
    bmesh.ops.scale(bm, vec=scale, verts=bm.verts)
    bm.to_mesh(mesh)
    bm.free()
    for p in mesh.polygons:
        p.use_smooth = True
    obj.location = loc
    obj.rotation_euler = rot
    assign_mat(obj, mat)
    return link_obj(obj, parent)


def add_torus(name, major_r, minor_r, loc, mat, rot=(0, 0, 0), major_seg=20, minor_seg=10, parent=None):
    bpy.ops.mesh.primitive_torus_add(
        major_radius=major_r,
        minor_radius=minor_r,
        major_segments=major_seg,
        minor_segments=minor_seg,
        location=loc,
        rotation=rot,
    )
    obj = bpy.context.active_object
    obj.name = name
    for p in obj.data.polygons:
        p.use_smooth = True
    assign_mat(obj, mat)
    if parent is not None:
        obj.parent = parent
    return obj


def add_roblox_base(root, P, torso_mat, leg_mat, arm_mat, skin_mat, head_mat=None,
                    add_face=True, eye_mat=None, wide_legs=False,
                    right_arm_rot=(0.08, 0.0, 0.0), left_arm_rot=(-0.06, 0.0, 0.0)):
    if head_mat is None:
        head_mat = skin_mat
    if eye_mat is None:
        eye_mat = P["eye_dark"]

    # Standard stylized Roblox R6/R15 proportions (meters ~ 1 stud scaled nicely: total height ~2.35m)
    # Feet at z = 0.0
    leg_w = 0.48 if wide_legs else 0.44
    leg_d = 0.48 if wide_legs else 0.46
    add_box("LeftLeg", (leg_w, leg_d, 0.88), (-0.25, 0.0, 0.44), leg_mat, bevel=0.05, parent=root)
    add_box("RightLeg", (leg_w, leg_d, 0.88), (0.25, 0.0, 0.44), leg_mat, bevel=0.05, parent=root)

    # Torso
    add_box("Torso", (0.96, 0.50, 0.88), (0.0, 0.0, 1.32), torso_mat, bevel=0.055, parent=root)

    # Arms (pivoted near shoulder)
    ra_pivot = bpy.data.objects.new("RightArmPivot", None)
    ra_pivot.location = (0.72, 0.0, 1.66)
    ra_pivot.rotation_euler = right_arm_rot
    link_obj(ra_pivot, root)
    add_box("RightArm", (0.42, 0.44, 0.68), (0.0, 0.0, -0.26), arm_mat, bevel=0.05, parent=ra_pivot)
    add_box("RightHand", (0.38, 0.38, 0.24), (0.0, 0.0, -0.70), skin_mat, bevel=0.045, parent=ra_pivot)

    la_pivot = bpy.data.objects.new("LeftArmPivot", None)
    la_pivot.location = (-0.72, 0.0, 1.66)
    la_pivot.rotation_euler = left_arm_rot
    link_obj(la_pivot, root)
    add_box("LeftArm", (0.42, 0.44, 0.68), (0.0, 0.0, -0.26), arm_mat, bevel=0.05, parent=la_pivot)
    add_box("LeftHand", (0.38, 0.38, 0.24), (0.0, 0.0, -0.70), skin_mat, bevel=0.045, parent=la_pivot)

    # Neck & Classic rounded Roblox Head
    add_cyl("Neck", 0.17, 0.14, (0.0, 0.0, 1.80), skin_mat, verts=14, parent=root)
    add_cyl("Head", 0.34, 0.56, (0.0, 0.0, 2.10), head_mat, verts=20, parent=root)
    add_sphere("HeadTop", 0.34, (0.0, 0.0, 2.34), head_mat, scale=(1, 1, 0.32), segments=20, rings=8, parent=root)
    add_sphere("HeadBot", 0.34, (0.0, 0.0, 1.86), head_mat, scale=(1, 1, 0.28), segments=20, rings=8, parent=root)

    if add_face:
        add_box("EyeL", (0.068, 0.04, 0.095), (-0.115, -0.325, 2.11), eye_mat, bevel=0.012, parent=root)
        add_box("EyeR", (0.068, 0.04, 0.095), (0.115, -0.325, 2.11), eye_mat, bevel=0.012, parent=root)
        add_box("BrowL", (0.11, 0.03, 0.025), (-0.115, -0.33, 2.19), P["hair_black"], rot=(0, -0.1, 0), bevel=0.005, parent=root)
        add_box("BrowR", (0.11, 0.03, 0.025), (0.115, -0.33, 2.19), P["hair_black"], rot=(0, 0.1, 0), bevel=0.005, parent=root)
        add_box("Mouth", (0.12, 0.03, 0.024), (0.0, -0.332, 1.98), P["eye_dark"], bevel=0.005, parent=root)

    return ra_pivot, la_pivot


def add_sandals(root, P, sock_mat=None, strap_mat=None):
    if sock_mat is None:
        sock_mat = P["white_cloth"]
    if strap_mat is None:
        strap_mat = P["crimson"]
    for side, x in (("L", -0.25), ("R", 0.25)):
        add_box(f"Sock{side}", (0.45, 0.49, 0.18), (x, -0.02, 0.11), sock_mat, bevel=0.03, parent=root)
        add_box(f"Sole{side}", (0.48, 0.54, 0.06), (x, -0.03, 0.03), P["wood_light"], bevel=0.015, parent=root)
        add_box(f"Strap{side}", (0.36, 0.10, 0.05), (x, -0.14, 0.085), strap_mat, bevel=0.01, parent=root)


def add_shihakusho_trim(root, P, sash_mat=None, collar_mat=None):
    if sash_mat is None:
        sash_mat = P["white_cloth"]
    if collar_mat is None:
        collar_mat = P["white_cloth"]
    # V-neck inner white collar
    add_box("CollarL", (0.14, 0.53, 0.44), (-0.16, -0.01, 1.56), collar_mat, rot=(0, 0.48, 0), bevel=0.015, parent=root)
    add_box("CollarR", (0.14, 0.53, 0.44), (0.16, -0.01, 1.56), collar_mat, rot=(0, -0.48, 0), bevel=0.015, parent=root)
    # Waist Obi sash
    add_box("Obi", (1.02, 0.56, 0.19), (0.0, 0.0, 0.96), sash_mat, bevel=0.03, parent=root)
    add_box("ObiKnot", (0.20, 0.16, 0.16), (0.0, -0.30, 0.96), sash_mat, bevel=0.03, parent=root)
    add_box("ObiTailL", (0.08, 0.06, 0.30), (-0.06, -0.31, 0.80), sash_mat, rot=(0, -0.18, 0), bevel=0.015, parent=root)
    add_box("ObiTailR", (0.08, 0.06, 0.28), (0.07, -0.31, 0.80), sash_mat, rot=(0, 0.22, 0), bevel=0.015, parent=root)


def add_katana(parent, P, hilt_mat=None, guard_mat=None, blade_mat=None, loc=(0, -0.14, -0.72), rot=(-1.25, 0.1, 0.0), length=1.35):
    if hilt_mat is None:
        hilt_mat = P["black_cloth"]
    if guard_mat is None:
        guard_mat = P["gold"]
    if blade_mat is None:
        blade_mat = P["steel"]
    sword = bpy.data.objects.new("Katana", None)
    sword.location = loc
    sword.rotation_euler = rot
    link_obj(sword, parent)
    add_cyl("Hilt", 0.042, 0.34, (0, 0, -0.16), hilt_mat, verts=12, parent=sword)
    add_cyl("Pommel", 0.048, 0.04, (0, 0, -0.34), guard_mat, verts=12, parent=sword)
    add_box("Guard", (0.16, 0.12, 0.035), (0, 0, 0.02), guard_mat, bevel=0.008, parent=sword)
    add_box("Blade", (0.032, 0.078, length), (0, 0.01, 0.04 + length * 0.5), blade_mat, bevel=0.006, parent=sword)
    add_cyl("BladeTip", 0.038, 0.18, (0, 0.01, 0.04 + length + 0.08), blade_mat, r_top=0.004, verts=6, parent=sword)
    return sword


def add_spiky_hair(root, mat, style="classic"):
    # Hair cap
    add_sphere("HairCap", 0.385, (0.0, 0.03, 2.28), mat, scale=(1.02, 1.05, 0.72), segments=16, rings=10, parent=root)
    if style == "classic":
        spikes = [
            ((0.0, -0.28, 2.46), (-0.55, 0.0, 0.0), (0.14, 0.36)),
            ((-0.18, -0.24, 2.42), (-0.45, -0.35, 0.2), (0.13, 0.34)),
            ((0.18, -0.24, 2.42), (-0.45, 0.35, -0.2), (0.13, 0.34)),
            ((-0.34, 0.0, 2.38), (0.0, -0.8, 0.1), (0.14, 0.32)),
            ((0.34, 0.0, 2.38), (0.0, 0.8, -0.1), (0.14, 0.32)),
            ((0.0, 0.26, 2.42), (0.85, 0.0, 0.0), (0.17, 0.40)),
            ((-0.20, 0.24, 2.38), (0.75, -0.45, 0.0), (0.14, 0.34)),
            ((0.20, 0.24, 2.38), (0.75, 0.45, 0.0), (0.14, 0.34)),
        ]
        for i, (loc, rot, (r, d)) in enumerate(spikes):
            add_cyl(f"HairSpike{i}", r, d, loc, mat, rot=rot, r_top=0.015, verts=6, parent=root)
    elif style == "swept_back":
        add_box("HairBack", (0.72, 0.36, 0.68), (0.0, 0.28, 2.18), mat, rot=(0.22, 0, 0), bevel=0.08, parent=root)
        add_box("HairSideL", (0.16, 0.20, 0.46), (-0.34, -0.16, 2.14), mat, rot=(0.08, 0, 0.12), bevel=0.04, parent=root)
        add_box("HairSideR", (0.16, 0.20, 0.46), (0.34, -0.16, 2.14), mat, rot=(0.08, 0, -0.12), bevel=0.04, parent=root)
        add_box("HairTop", (0.72, 0.66, 0.22), (0.0, 0.04, 2.45), mat, rot=(0.15, 0, 0), bevel=0.06, parent=root)
    elif style == "wild":
        spikes = [
            ((0.0, -0.32, 2.40), (-0.95, 0.0, 0.0), (0.13, 0.38)),
            ((-0.24, -0.26, 2.34), (-0.75, -0.55, 0.2), (0.14, 0.40)),
            ((0.24, -0.26, 2.34), (-0.75, 0.55, -0.2), (0.14, 0.40)),
            ((0.0, 0.06, 2.62), (0.15, 0.0, 0.0), (0.18, 0.44)),
            ((-0.28, 0.08, 2.52), (0.25, -0.85, 0.0), (0.16, 0.42)),
            ((0.28, 0.08, 2.52), (0.25, 0.85, 0.0), (0.16, 0.42)),
            ((0.0, 0.32, 2.34), (1.15, 0.0, 0.0), (0.19, 0.46)),
            ((-0.26, 0.28, 2.26), (1.05, -0.55, 0.0), (0.15, 0.40)),
            ((0.26, 0.28, 2.26), (1.05, 0.55, 0.0), (0.15, 0.40)),
        ]
        for i, (loc, rot, (r, d)) in enumerate(spikes):
            add_cyl(f"HairWild{i}", r, d, loc, mat, rot=rot, r_top=0.012, verts=6, parent=root)
    elif style == "neat":
        add_box("HairSideL", (0.14, 0.34, 0.42), (-0.33, -0.02, 2.22), mat, bevel=0.04, parent=root)
        add_box("HairSideR", (0.14, 0.34, 0.42), (0.33, -0.02, 2.22), mat, bevel=0.04, parent=root)
        add_box("HairBangL", (0.28, 0.14, 0.24), (-0.15, -0.32, 2.30), mat, rot=(0.2, 0.22, 0), bevel=0.03, parent=root)
        add_box("HairBangR", (0.28, 0.14, 0.24), (0.15, -0.32, 2.30), mat, rot=(0.2, -0.22, 0), bevel=0.03, parent=root)
        add_box("HairBack", (0.68, 0.24, 0.48), (0.0, 0.26, 2.18), mat, bevel=0.06, parent=root)


# ============================================================
# 10 BLEACH ROBLOX NPC BUILDERS
# ============================================================

def build_01_shinigami_trainee(root, P):
    ra, la = add_roblox_base(
        root, P, P["black_cloth"], P["black_cloth"], P["black_cloth"], P["skin_light"],
        wide_legs=True, right_arm_rot=(-0.45, 0.0, -0.15), left_arm_rot=(0.12, 0.0, 0.10)
    )
    add_shihakusho_trim(root, P)
    add_sandals(root, P, sock_mat=P["white_cloth"], strap_mat=P["white_cloth"])
    add_spiky_hair(root, P["hair_black"], "classic")
    # White hachimaki headband
    add_cyl("Headband", 0.358, 0.085, (0.0, 0.0, 2.27), P["white_cloth"], verts=20, parent=root)
    add_box("HeadbandTailL", (0.07, 0.03, 0.34), (-0.06, 0.36, 2.14), P["white_cloth"], rot=(0.25, -0.2, 0), bevel=0.01, parent=root)
    add_box("HeadbandTailR", (0.07, 0.03, 0.28), (0.06, 0.36, 2.16), P["white_cloth"], rot=(0.22, 0.25, 0), bevel=0.01, parent=root)
    # Wooden bokken training sword
    add_katana(ra, P, hilt_mat=P["wood_dark"], guard_mat=P["wood_dark"], blade_mat=P["wood_light"],
               loc=(0.0, -0.12, -0.70), rot=(-1.05, 0.05, 0.0), length=1.22)


def build_02_gotei_captain(root, P):
    ra, la = add_roblox_base(
        root, P, P["black_cloth"], P["black_cloth"], P["white_cloth"], P["skin_light"],
        wide_legs=True, right_arm_rot=(-0.22, 0.0, -0.08), left_arm_rot=(0.10, 0.0, 0.10)
    )
    add_shihakusho_trim(root, P)
    add_sandals(root, P, sock_mat=P["white_cloth"], strap_mat=P["black_cloth"])
    # White Captain Haori coat panels
    add_box("HaoriBack", (1.06, 0.14, 1.38), (0.0, 0.26, 1.08), P["white_cloth"], bevel=0.04, parent=root)
    add_box("HaoriFrontL", (0.34, 0.13, 1.24), (-0.36, -0.25, 1.15), P["white_cloth"], bevel=0.03, parent=root)
    add_box("HaoriFrontR", (0.34, 0.13, 1.24), (0.36, -0.25, 1.15), P["white_cloth"], bevel=0.03, parent=root)
    add_box("HaoriShoulderL", (0.34, 0.62, 0.12), (-0.36, 0.0, 1.76), P["white_cloth"], bevel=0.03, parent=root)
    add_box("HaoriShoulderR", (0.34, 0.62, 0.12), (0.36, 0.0, 1.76), P["white_cloth"], bevel=0.03, parent=root)
    # Iconic black diamond pattern hem along Haori bottom
    for i in range(-2, 3):
        add_box(f"DiamondBack{i}", (0.14, 0.06, 0.14), (i * 0.20, 0.32, 0.50), P["black_cloth"], rot=(0, 0.785, 0), bevel=0.01, parent=root)
    add_box("DiamondFrontL", (0.13, 0.05, 0.13), (-0.36, -0.31, 0.64), P["black_cloth"], rot=(0, 0.785, 0), bevel=0.01, parent=root)
    add_box("DiamondFrontR", (0.13, 0.05, 0.13), (0.36, -0.31, 0.64), P["black_cloth"], rot=(0, 0.785, 0), bevel=0.01, parent=root)
    # Gold clasp cord on chest
    add_cyl("HaoriCord", 0.025, 0.42, (0.0, -0.31, 1.48), P["gold"], rot=(0, 1.57, 0), verts=8, parent=root)
    add_spiky_hair(root, P["hair_silver"], "swept_back")
    # Captain Katana
    add_katana(ra, P, hilt_mat=P["white_cloth"], guard_mat=P["gold"], blade_mat=P["steel"],
               loc=(0.0, -0.14, -0.72), rot=(-1.32, 0.0, -0.1), length=1.42)


def build_03_gotei_lieutenant(root, P):
    ra, la = add_roblox_base(
        root, P, P["black_cloth"], P["black_cloth"], P["black_cloth"], P["skin_tan"],
        wide_legs=True, right_arm_rot=(-0.38, 0.0, -0.12), left_arm_rot=(0.15, 0.0, 0.14)
    )
    add_shihakusho_trim(root, P)
    add_sandals(root, P, sock_mat=P["white_cloth"], strap_mat=P["crimson"])
    # Crimson scarf wrapping neck + trailing tail
    add_torus("ScarfNeck", 0.34, 0.09, (0.0, 0.0, 1.82), P["crimson"], parent=root)
    add_box("ScarfTail1", (0.20, 0.07, 0.72), (0.18, 0.34, 1.48), P["crimson"], rot=(0.24, -0.18, 0), bevel=0.02, parent=root)
    add_box("ScarfTail2", (0.16, 0.06, 0.50), (0.28, 0.42, 1.12), P["crimson"], rot=(0.35, -0.24, 0), bevel=0.02, parent=root)
    # Lieutenant Armband (Fukutaicho badge) on left arm
    add_box("Armband", (0.46, 0.48, 0.18), (0.0, 0.0, -0.16), P["white_cloth"], bevel=0.02, parent=la)
    add_box("ArmbandEmblem", (0.04, 0.16, 0.12), (-0.23, 0.0, -0.16), P["gold"], bevel=0.008, parent=la)
    add_spiky_hair(root, P["hair_auburn"], "wild")
    add_katana(ra, P, hilt_mat=P["teal_wrap"], guard_mat=P["bronze"], blade_mat=P["steel"],
               loc=(0.0, -0.14, -0.72), rot=(-1.12, 0.12, 0.0), length=1.38)


def build_04_hollow_basic(root, P):
    ra, la = add_roblox_base(
        root, P, P["obsidian"], P["obsidian"], P["obsidian"], P["obsidian"],
        head_mat=P["obsidian"], add_face=False,
        right_arm_rot=(-0.55, 0.0, -0.18), left_arm_rot=(-0.48, 0.0, 0.18)
    )
    # Claws on both hands
    for pivot, side in ((ra, 1), (la, -1)):
        for ci, ox in enumerate((-0.11, 0.0, 0.11)):
            add_cyl(f"Claw{side}_{ci}", 0.032, 0.24, (ox, -0.14, -0.84), P["bone"],
                    rot=(-0.55, 0.0, 0.0), r_top=0.005, verts=6, parent=pivot)
    # Hollow Chest Hole (void center + white bone ring)
    add_torus("HollowHoleRim", 0.17, 0.045, (0.0, -0.26, 1.38), P["bone"], rot=(1.57, 0, 0), parent=root)
    add_cyl("HollowHoleVoid", 0.16, 0.06, (0.0, -0.25, 1.38), P["void_black"], rot=(1.57, 0, 0), verts=16, parent=root)
    # Bone rib plates wrapping shoulders/chest
    for z in (1.58, 1.32, 1.10):
        add_box(f"RibL_{z}", (0.34, 0.56, 0.08), (-0.34, 0.0, z), P["bone"], rot=(0, 0.12, 0), bevel=0.02, parent=root)
        add_box(f"RibR_{z}", (0.34, 0.56, 0.08), (0.34, 0.0, z), P["bone"], rot=(0, -0.12, 0), bevel=0.02, parent=root)
    # Bone-white Hollow skull mask
    add_box("MaskFace", (0.64, 0.22, 0.62), (0.0, -0.28, 2.12), P["bone"], bevel=0.07, parent=root)
    add_box("MaskJaw", (0.50, 0.22, 0.24), (0.0, -0.30, 1.88), P["bone"], bevel=0.05, parent=root)
    # Deep dark eye sockets + glowing crimson eyes
    add_box("SocketL", (0.18, 0.08, 0.13), (-0.15, -0.38, 2.16), P["void_black"], rot=(0, -0.22, 0), bevel=0.02, parent=root)
    add_box("SocketR", (0.18, 0.08, 0.13), (0.15, -0.38, 2.16), P["void_black"], rot=(0, 0.22, 0), bevel=0.02, parent=root)
    add_sphere("GlowEyeL", 0.048, (-0.15, -0.40, 2.16), P["glow_red"], parent=root)
    add_sphere("GlowEyeR", 0.048, (0.15, -0.40, 2.16), P["glow_red"], parent=root)
    # Teeth slits
    for i in range(-2, 3):
        add_box(f"Tooth{i}", (0.045, 0.06, 0.09), (i * 0.085, -0.40, 1.90), P["void_black"], bevel=0.008, parent=root)
    # Curved bone horns
    add_cyl("HornL1", 0.09, 0.42, (-0.30, -0.18, 2.48), P["bone"], rot=(-0.35, -0.55, 0), r_top=0.022, verts=8, parent=root)
    add_cyl("HornR1", 0.09, 0.42, (0.30, -0.18, 2.48), P["bone"], rot=(-0.35, 0.55, 0), r_top=0.022, verts=8, parent=root)


def build_05_menos_grande(root, P):
    # Towering Menos Grande (Gillian) silhouette ~3.9m tall
    add_cyl("CloakLower", 0.86, 2.10, (0.0, 0.0, 1.05), P["obsidian"], r_top=0.58, verts=16, parent=root)
    add_cyl("CloakUpper", 0.58, 1.15, (0.0, 0.0, 2.60), P["obsidian"], r_top=0.44, verts=16, parent=root)
    # Vertical seam folds on cloak
    for i in range(6):
        ang = i * (math.pi / 3.0)
        x = math.sin(ang) * 0.68
        y = -math.cos(ang) * 0.68
        add_box(f"Fold{i}", (0.10, 0.14, 2.40), (x, y, 1.30), P["void_black"], rot=(0, 0, -ang), bevel=0.02, parent=root)
    # Subtle hunched shoulder spikes
    add_cyl("ShoulderL", 0.22, 0.60, (-0.52, 0.0, 3.00), P["obsidian"], rot=(0, -0.45, 0), r_top=0.06, verts=8, parent=root)
    add_cyl("ShoulderR", 0.22, 0.60, (0.52, 0.0, 3.00), P["obsidian"], rot=(0, 0.45, 0), r_top=0.06, verts=8, parent=root)
    # Dark jagged collar framing mask
    add_cyl("CollarRing", 0.46, 0.34, (0.0, 0.0, 3.22), P["void_black"], r_top=0.54, verts=10, parent=root)
    # Elongated iconic Menos mask
    add_box("MenosHead", (0.58, 0.54, 0.88), (0.0, -0.06, 3.60), P["bone"], bevel=0.10, parent=root)
    # Long iconic Menos nose
    add_box("MenosNose", (0.13, 0.58, 0.14), (0.0, -0.52, 3.62), P["bone"], rot=(0.08, 0, 0), bevel=0.03, parent=root)
    # Glowing amber-red eyes
    add_box("MenosEyeSocketL", (0.16, 0.08, 0.12), (-0.15, -0.32, 3.74), P["void_black"], bevel=0.015, parent=root)
    add_box("MenosEyeSocketR", (0.16, 0.08, 0.12), (0.15, -0.32, 3.74), P["void_black"], bevel=0.015, parent=root)
    add_sphere("MenosEyeL", 0.045, (-0.15, -0.34, 3.74), P["glow_amber"], parent=root)
    add_sphere("MenosEyeR", 0.045, (0.15, -0.34, 3.74), P["glow_amber"], parent=root)
    # Jagged grin line
    add_box("MenosMouth", (0.40, 0.07, 0.055), (0.0, -0.33, 3.38), P["void_black"], bevel=0.01, parent=root)
    for i in range(-3, 4):
        add_box(f"MenosTooth{i}", (0.035, 0.08, 0.12), (i * 0.055, -0.335, 3.38), P["bone"], bevel=0.005, parent=root)


def build_06_arrancar_espada(root, P):
    ra, la = add_roblox_base(
        root, P, P["white_cloth"], P["black_cloth"], P["white_cloth"], P["skin_pale"],
        wide_legs=True, right_arm_rot=(-0.18, 0.0, -0.10), left_arm_rot=(0.08, 0.0, 0.10)
    )
    # High-collar white Espada coat + black center trim + flared tails
    add_box("CoatTrimCenter", (0.12, 0.53, 0.90), (0.0, -0.005, 1.32), P["black_cloth"], bevel=0.015, parent=root)
    add_box("HighCollarL", (0.12, 0.44, 0.24), (-0.34, 0.04, 1.84), P["white_cloth"], bevel=0.02, parent=root)
    add_box("HighCollarR", (0.12, 0.44, 0.24), (0.34, 0.04, 1.84), P["white_cloth"], bevel=0.02, parent=root)
    add_box("HighCollarB", (0.76, 0.12, 0.28), (0.0, 0.24, 1.86), P["white_cloth"], bevel=0.02, parent=root)
    add_box("CoatTailL", (0.44, 0.14, 0.56), (-0.28, 0.22, 0.64), P["white_cloth"], rot=(0.14, 0, 0), bevel=0.03, parent=root)
    add_box("CoatTailR", (0.44, 0.14, 0.56), (0.28, 0.22, 0.64), P["white_cloth"], rot=(0.14, 0, 0), bevel=0.03, parent=root)
    add_box("SashBlack", (1.02, 0.56, 0.18), (0.0, 0.0, 0.96), P["black_cloth"], bevel=0.025, parent=root)
    # Chest hollow hole emblem
    add_torus("EspadaHole", 0.11, 0.028, (0.0, -0.268, 1.48), P["bone"], rot=(1.57, 0, 0), parent=root)
    add_cyl("EspadaVoid", 0.10, 0.04, (0.0, -0.262, 1.48), P["void_black"], rot=(1.57, 0, 0), verts=14, parent=root)
    # Shoes
    add_sandals(root, P, sock_mat=P["black_cloth"], strap_mat=P["white_cloth"])
    # Sleek navy-black hair
    add_spiky_hair(root, P["hair_navy"], "swept_back")
    # Broken Hollow mask fragment on right cheek/jaw
    add_box("MaskFrag", (0.30, 0.24, 0.26), (0.22, -0.24, 1.98), P["bone"], rot=(0.0, 0.12, -0.32), bevel=0.04, parent=root)
    add_cyl("MaskFragHorn", 0.055, 0.22, (0.38, -0.18, 2.08), P["bone"], rot=(-0.2, 0.85, 0), r_top=0.012, verts=8, parent=root)
    # Sleek Arrancar katana
    add_katana(ra, P, hilt_mat=P["white_cloth"], guard_mat=P["dark_steel"], blade_mat=P["steel"],
               loc=(0.0, -0.14, -0.72), rot=(-1.42, 0.0, -0.08), length=1.40)


def build_07_quincy_archer(root, P):
    ra, la = add_roblox_base(
        root, P, P["white_cloth"], P["white_cloth"], P["white_cloth"], P["skin_light"],
        right_arm_rot=(-0.65, 0.0, -0.12), left_arm_rot=(-1.48, 0.0, 0.08)
    )
    # Quincy blue cross emblem on chest + blue trim
    add_box("CrossV", (0.09, 0.04, 0.42), (0.0, -0.265, 1.40), P["quincy_blue"], bevel=0.008, parent=root)
    add_box("CrossH", (0.34, 0.04, 0.09), (0.0, -0.265, 1.46), P["quincy_blue"], bevel=0.008, parent=root)
    add_box("Belt", (1.02, 0.56, 0.12), (0.0, 0.0, 0.96), P["quincy_blue"], bevel=0.02, parent=root)
    add_box("BeltBuckle", (0.18, 0.08, 0.16), (0.0, -0.30, 0.96), P["steel"], bevel=0.015, parent=root)
    # Boots
    add_box("BootL", (0.46, 0.50, 0.24), (-0.25, -0.02, 0.12), P["white_cloth"], bevel=0.03, parent=root)
    add_box("BootR", (0.46, 0.50, 0.24), (0.25, -0.02, 0.12), P["white_cloth"], bevel=0.03, parent=root)
    # Flowing white Quincy cape with blue border trim
    add_box("Cape", (1.06, 0.10, 1.56), (0.0, 0.30, 1.00), P["white_cloth"], rot=(0.14, 0, 0), bevel=0.03, parent=root)
    add_box("CapeTrim", (1.08, 0.12, 0.10), (0.0, 0.40, 0.26), P["quincy_blue"], rot=(0.14, 0, 0), bevel=0.015, parent=root)
    # Neat navy hair + stylish glasses frame
    add_spiky_hair(root, P["hair_navy"], "neat")
    add_box("GlassFrameL", (0.14, 0.03, 0.09), (-0.115, -0.355, 2.11), P["steel"], bevel=0.008, parent=root)
    add_box("GlassFrameR", (0.14, 0.03, 0.09), (0.115, -0.355, 2.11), P["steel"], bevel=0.008, parent=root)
    add_box("GlassBridge", (0.09, 0.03, 0.025), (0.0, -0.355, 2.12), P["steel"], bevel=0.005, parent=root)
    # Glowing Cyan Reishi Spirit Bow held forward by Left Arm
    bow = bpy.data.objects.new("ReishiBow", None)
    bow.location = (0.0, -0.10, -0.78)
    bow.rotation_euler = (1.57, 0.0, 0.0)
    link_obj(bow, la)
    # Bow curved arcs (segmented stylized crystalline energy)
    add_box("BowGrip", (0.07, 0.10, 0.30), (0, 0, 0), P["glow_cyan"], bevel=0.015, parent=bow)
    add_box("BowUp1", (0.06, 0.09, 0.42), (0, 0.12, 0.32), P["glow_cyan"], rot=(-0.55, 0, 0), bevel=0.015, parent=bow)
    add_box("BowUp2", (0.05, 0.07, 0.38), (0, 0.34, 0.62), P["glow_cyan"], rot=(-0.95, 0, 0), bevel=0.012, parent=bow)
    add_box("BowDn1", (0.06, 0.09, 0.42), (0, 0.12, -0.32), P["glow_cyan"], rot=(0.55, 0, 0), bevel=0.015, parent=bow)
    add_box("BowDn2", (0.05, 0.07, 0.38), (0, 0.34, -0.62), P["glow_cyan"], rot=(0.95, 0, 0), bevel=0.012, parent=bow)
    # Bow string & glowing spirit arrow
    add_cyl("BowString", 0.012, 1.48, (0, 0.48, 0.0), P["glow_cyan"], verts=6, parent=bow)
    add_cyl("ArrowShaft", 0.020, 0.92, (0, 0.06, 0.0), P["glow_cyan"], rot=(1.57, 0, 0), verts=6, parent=bow)
    add_cyl("ArrowHead", 0.058, 0.22, (0, -0.44, 0.0), P["glow_cyan"], rot=(1.57, 0, 0), r_top=0.004, verts=4, parent=bow)


def build_08_visored_fighter(root, P):
    ra, la = add_roblox_base(
        root, P, P["charcoal"], P["black_cloth"], P["charcoal"], P["skin_light"],
        add_face=False, right_arm_rot=(-0.34, 0.0, -0.14), left_arm_rot=(0.14, 0.0, 0.12)
    )
    add_shihakusho_trim(root, P, sash_mat=P["crimson"], collar_mat=P["dark_red"])
    add_sandals(root, P, sock_mat=P["white_cloth"], strap_mat=P["gold"])
    # Fingerless dark gloves
    add_box("GloveR", (0.40, 0.40, 0.14), (0.0, 0.0, -0.66), P["obsidian"], bevel=0.03, parent=ra)
    add_box("GloveL", (0.40, 0.40, 0.14), (0.0, 0.0, -0.66), P["obsidian"], bevel=0.03, parent=la)
    # Wild golden spiky hair
    add_spiky_hair(root, P["hair_gold"], "wild")
    # Iconic Visored white & crimson striped Hollow mask covering face
    add_box("VisoredMask", (0.64, 0.22, 0.58), (0.0, -0.28, 2.11), P["bone"], bevel=0.065, parent=root)
    # Crimson jagged stripes on left half of mask
    add_box("MaskStripe1", (0.20, 0.04, 0.11), (-0.18, -0.39, 2.26), P["crimson"], rot=(0, -0.38, 0), bevel=0.008, parent=root)
    add_box("MaskStripe2", (0.22, 0.04, 0.09), (-0.16, -0.39, 2.02), P["crimson"], rot=(0, -0.25, 0), bevel=0.008, parent=root)
    # Dark eye slots + glowing golden Hollow eye
    add_box("VSocketL", (0.17, 0.07, 0.11), (-0.14, -0.385, 2.14), P["void_black"], rot=(0, -0.2, 0), bevel=0.015, parent=root)
    add_box("VSocketR", (0.17, 0.07, 0.11), (0.14, -0.385, 2.14), P["void_black"], rot=(0, 0.2, 0), bevel=0.015, parent=root)
    add_sphere("VEyeL", 0.044, (-0.14, -0.405, 2.14), P["glow_gold"], parent=root)
    add_sphere("VEyeR", 0.044, (0.14, -0.405, 2.14), P["glow_gold"], parent=root)
    # Teeth slit
    add_box("VTeeth", (0.40, 0.06, 0.08), (0.0, -0.39, 1.92), P["void_black"], bevel=0.01, parent=root)
    # Black-bladed Katana (Zangetsu/Bankai style)
    add_katana(ra, P, hilt_mat=P["crimson"], guard_mat=P["dark_steel"], blade_mat=P["dark_steel"],
               loc=(0.0, -0.14, -0.72), rot=(-1.20, 0.08, -0.05), length=1.42)


def build_09_zanpakuto_merchant(root, P):
    ra, la = add_roblox_base(
        root, P, P["olive"], P["black_cloth"], P["forest_green"], P["skin_light"],
        wide_legs=True, right_arm_rot=(-0.22, 0.0, -0.10), left_arm_rot=(0.10, 0.0, 0.10)
    )
    add_shihakusho_trim(root, P, sash_mat=P["white_cloth"], collar_mat=P["cream"])
    # Wooden geta sandals
    for side, x in (("L", -0.25), ("R", 0.25)):
        add_box(f"GetaSock{side}", (0.44, 0.48, 0.16), (x, -0.02, 0.18), P["white_cloth"], bevel=0.03, parent=root)
        add_box(f"GetaBase{side}", (0.48, 0.54, 0.06), (x, -0.02, 0.10), P["wood_light"], bevel=0.01, parent=root)
        add_box(f"GetaToothF{side}", (0.44, 0.09, 0.08), (x, -0.18, 0.04), P["wood_dark"], bevel=0.01, parent=root)
        add_box(f"GetaToothB{side}", (0.44, 0.09, 0.08), (x, 0.14, 0.04), P["wood_dark"], bevel=0.01, parent=root)
    # Iconic green & white striped bucket hat
    add_cyl("HatBrim", 0.62, 0.07, (0.0, 0.0, 2.38), P["white_cloth"], r_top=0.52, verts=16, parent=root)
    add_cyl("HatCrown", 0.45, 0.30, (0.0, 0.0, 2.54), P["forest_green"], r_top=0.40, verts=16, parent=root)
    # Vertical white stripes around hat crown
    for i in range(6):
        ang = i * (math.pi / 3.0)
        x = math.sin(ang) * 0.415
        y = -math.cos(ang) * 0.415
        add_box(f"HatStripe{i}", (0.14, 0.05, 0.29), (x, y, 2.54), P["white_cloth"], rot=(0, 0, -ang), bevel=0.008, parent=root)
    # Bamboo scroll tube backpack
    add_cyl("ScrollTube", 0.12, 1.12, (0.06, 0.36, 1.44), P["bamboo"], rot=(0.0, 0.58, 0.0), verts=12, parent=root)
    add_cyl("ScrollCapT", 0.13, 0.08, (0.36, 0.36, 1.90), P["wood_dark"], rot=(0.0, 0.58, 0.0), verts=12, parent=root)
    add_cyl("ScrollCapB", 0.13, 0.08, (-0.24, 0.36, 0.98), P["wood_dark"], rot=(0.0, 0.58, 0.0), verts=12, parent=root)
    # Cane-sword staff (Shikomizue) with jade spirit seal wrap
    cane = bpy.data.objects.new("CaneStaff", None)
    cane.location = (0.0, -0.14, -0.72)
    cane.rotation_euler = (-1.35, 0.0, 0.0)
    link_obj(cane, ra)
    add_cyl("CaneBody", 0.042, 1.62, (0, 0, 0.20), P["wood_light"], verts=12, parent=cane)
    add_cyl("CaneWrap", 0.048, 0.16, (0, 0, 0.62), P["jade"], verts=12, parent=cane)
    add_box("CaneHandle", (0.08, 0.22, 0.08), (0, -0.07, 1.02), P["wood_dark"], bevel=0.02, parent=cane)


def build_10_soul_gate_sentinel(root, P):
    ra, la = add_roblox_base(
        root, P, P["slate_indigo"], P["slate_indigo"], P["slate_indigo"], P["skin_tan"],
        wide_legs=True, right_arm_rot=(-0.18, 0.0, -0.10), left_arm_rot=(-0.58, 0.0, 0.12)
    )
    add_shihakusho_trim(root, P, sash_mat=P["bronze"], collar_mat=P["white_cloth"])
    add_sandals(root, P, sock_mat=P["white_cloth"], strap_mat=P["bronze"])
    # Armored chest plate & gold samurai shoulder pauldrons
    add_box("ChestPlate", (0.98, 0.54, 0.44), (0.0, -0.02, 1.46), P["charcoal"], bevel=0.04, parent=root)
    add_box("ChestTrim", (0.62, 0.06, 0.09), (0.0, -0.29, 1.56), P["gold"], bevel=0.012, parent=root)
    add_box("PauldronL", (0.28, 0.58, 0.44), (-0.86, 0.0, 1.72), P["bronze"], rot=(0, -0.28, 0), bevel=0.03, parent=root)
    add_box("PauldronR", (0.28, 0.58, 0.44), (0.86, 0.0, 1.72), P["bronze"], rot=(0, 0.28, 0), bevel=0.03, parent=root)
    add_box("PauldronTrimL", (0.30, 0.60, 0.07), (-0.90, 0.0, 1.54), P["gold"], rot=(0, -0.28, 0), bevel=0.01, parent=root)
    add_box("PauldronTrimR", (0.30, 0.60, 0.07), (0.90, 0.0, 1.54), P["gold"], rot=(0, 0.28, 0), bevel=0.01, parent=root)
    # Hair + Sentinel headband with gold crest disc
    add_spiky_hair(root, P["hair_black"], "neat")
    add_cyl("SentinelBand", 0.36, 0.09, (0.0, 0.0, 2.27), P["white_cloth"], verts=20, parent=root)
    add_cyl("SentinelCrest", 0.09, 0.04, (0.0, -0.36, 2.27), P["gold"], rot=(1.57, 0, 0), verts=16, parent=root)
    # Tall Naginata polearm in right hand
    pole = bpy.data.objects.new("Naginata", None)
    pole.location = (0.06, -0.14, -0.72)
    pole.rotation_euler = (-0.08, 0.0, 0.0)
    link_obj(pole, ra)
    add_cyl("PoleShaft", 0.038, 2.65, (0, 0, 0.55), P["wood_dark"], verts=10, parent=pole)
    add_cyl("PoleCollar", 0.056, 0.14, (0, 0, 1.88), P["gold"], verts=10, parent=pole)
    add_box("NaginataBlade", (0.035, 0.11, 0.72), (0, 0.02, 2.28), P["steel"], rot=(0.06, 0, 0), bevel=0.006, parent=pole)
    add_cyl("NaginataTip", 0.055, 0.22, (0, 0.04, 2.68), P["steel"], r_top=0.005, verts=6, parent=pole)
    # Glowing Spirit Lantern (Chochin) carried in left hand
    lantern = bpy.data.objects.new("SpiritLantern", None)
    lantern.location = (0.0, -0.12, -0.78)
    lantern.rotation_euler = (0.58, 0.0, 0.0)
    link_obj(lantern, la)
    add_cyl("LanternHandle", 0.022, 0.34, (0, -0.06, 0.0), P["wood_dark"], rot=(1.57, 0, 0), verts=8, parent=lantern)
    add_sphere("LanternGlow", 0.17, (0, -0.22, -0.24), P["glow_amber"], scale=(1.0, 1.0, 1.28), parent=lantern)
    add_cyl("LanternCapT", 0.14, 0.05, (0, -0.22, -0.04), P["obsidian"], verts=14, parent=lantern)
    add_cyl("LanternCapB", 0.13, 0.05, (0, -0.22, -0.44), P["obsidian"], verts=14, parent=lantern)


NPC_SPECS = [
    ("01_shinigami_trainee", "Shinigami Trainee", "متدرب شينيغامي", "Soul Society", build_01_shinigami_trainee),
    ("02_gotei_captain", "Gotei 13 Captain", "قائد فرقة - غوتيه 13", "Soul Society", build_02_gotei_captain),
    ("03_gotei_lieutenant", "Gotei 13 Lieutenant", "نائب قائد فرقة", "Soul Society", build_03_gotei_lieutenant),
    ("04_hollow_basic", "Basic Hollow", "هولو عادي", "Hueco Mundo", build_04_hollow_basic),
    ("05_menos_grande", "Menos Grande", "مينوس غراندي (جيليان)", "Hueco Mundo", build_05_menos_grande),
    ("06_arrancar_espada", "Arrancar Espada", "أرانكار / إسبادا", "Hueco Mundo", build_06_arrancar_espada),
    ("07_quincy_archer", "Quincy Archer", "كوينشي - رامي سهام", "Wandenreich", build_07_quincy_archer),
    ("08_visored_fighter", "Visored Fighter", "فايزورد", "Rogue", build_08_visored_fighter),
    ("09_zanpakuto_merchant", "Zanpakuto Merchant", "تاجر زانباكتو", "Merchant", build_09_zanpakuto_merchant),
    ("10_soul_gate_sentinel", "Soul Gate Sentinel", "حارس بوابة مجتمع الأرواح", "Soul Society", build_10_soul_gate_sentinel),
]


def setup_render_studio(cam_dist=6.2, cam_z=1.55, target_z=1.25):
    scene = bpy.context.scene
    scene.render.engine = 'CYCLES'
    scene.cycles.device = 'CPU'
    scene.cycles.samples = 24
    scene.cycles.use_denoising = False
    scene.render.resolution_x = 520
    scene.render.resolution_y = 580
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = 'PNG'
    scene.render.film_transparent = True
    scene.view_settings.view_transform = 'Standard'

    world = bpy.data.worlds.new("StudioWorld")
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = (0.08, 0.09, 0.12, 1.0)
        bg.inputs["Strength"].default_value = 0.7

    # Key light
    key = bpy.data.lights.new("KeyLight", type='AREA')
    key.energy = 260
    key.size = 3.5
    key_obj = bpy.data.objects.new("KeyLight", key)
    key_obj.location = (3.4, -4.2, 4.6)
    scene.collection.objects.link(key_obj)

    # Fill light
    fill = bpy.data.lights.new("FillLight", type='AREA')
    fill.energy = 110
    fill.size = 4.0
    fill.color = (0.78, 0.86, 1.0)
    fill_obj = bpy.data.objects.new("FillLight", fill)
    fill_obj.location = (-3.6, -3.2, 2.8)
    scene.collection.objects.link(fill_obj)

    # Rim light
    rim = bpy.data.lights.new("RimLight", type='AREA')
    rim.energy = 180
    rim.size = 3.0
    rim.color = (1.0, 0.96, 0.90)
    rim_obj = bpy.data.objects.new("RimLight", rim)
    rim_obj.location = (0.4, 4.2, 3.8)
    scene.collection.objects.link(rim_obj)

    def aim_at(obj, tgt):
        direction = Vector(tgt) - obj.location
        obj.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()

    aim_at(key_obj, (0, 0, target_z))
    aim_at(fill_obj, (0, 0, target_z))
    aim_at(rim_obj, (0, 0, target_z))

    # Camera
    cam_data = bpy.data.cameras.new("Camera")
    cam_data.lens = 50
    cam_obj = bpy.data.objects.new("Camera", cam_data)
    cam_obj.location = (cam_dist * 0.34, -cam_dist * 0.94, cam_z)
    aim_at(cam_obj, (0, 0, target_z))
    scene.collection.objects.link(cam_obj)
    scene.camera = cam_obj


def compute_stats(root):
    verts = 0
    tris = 0
    for obj in [root] + list(root.children_recursive):
        if obj.type == 'MESH' and obj.data:
            verts += len(obj.data.vertices)
            for p in obj.data.polygons:
                tris += max(1, len(p.vertices) - 2)
    return verts, tris


def main():
    meta = []
    only_render = "--render" in sys.argv
    for slug, name_en, name_ar, faction, builder in NPC_SPECS:
        clear_scene()
        P = make_palette()
        root = bpy.data.objects.new(slug, None)
        bpy.context.scene.collection.objects.link(root)
        builder(root, P)
        bpy.context.view_layer.update()

        verts, tris = compute_stats(root)

        # Save individual .blend
        blend_path = os.path.join(BLEND_DIR, f"{slug}.blend")
        bpy.ops.wm.save_as_mainfile(filepath=blend_path)

        # Export .glb (Y-up for Roblox & Three.js)
        glb_path = os.path.join(GLB_DIR, f"{slug}.glb")
        bpy.ops.export_scene.gltf(
            filepath=glb_path,
            export_format='GLB',
            use_selection=False,
            export_yup=True,
            export_apply=True,
            export_materials='EXPORT',
        )

        # Export .obj
        obj_path = os.path.join(OBJ_DIR, f"{slug}.obj")
        bpy.ops.wm.obj_export(
            filepath=obj_path,
            export_selected_objects=False,
            export_materials=True,
        )

        # Render clean preview PNG
        if slug == "05_menos_grande":
            setup_render_studio(cam_dist=8.4, cam_z=2.4, target_z=2.0)
        else:
            setup_render_studio(cam_dist=5.8, cam_z=1.55, target_z=1.28)
        png_path = os.path.join(RENDER_DIR, f"{slug}.png")
        bpy.context.scene.render.filepath = png_path
        bpy.ops.render.render(write_still=True)

        glb_size = os.path.getsize(glb_path)
        meta.append({
            "slug": slug,
            "name_en": name_en,
            "name_ar": name_ar,
            "faction": faction,
            "vertices": verts,
            "triangles": tris,
            "glb_bytes": glb_size,
            "glb": f"{slug}.glb",
            "obj": f"{slug}.obj",
            "blend": f"{slug}.blend",
            "render": f"{slug}.png",
        })
        print(f"[DONE] {slug}: {verts} verts, {tris} tris, {glb_size} bytes GLB")

    with open(os.path.join(OUT_DIR, "models_meta.json"), "w", encoding="utf-8") as f:
        json.dump(meta, f, ensure_ascii=False, indent=2)

    print("ALL 10 BLEACH ROBLOX NPCS GENERATED SUCCESSFULLY!")


if __name__ == "__main__":
    main()
