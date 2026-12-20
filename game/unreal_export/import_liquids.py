"""Imports the water, lava and crater of Land City (build_liquids.py), makes their materials and puts them in L_LandCity.
Run in the open editor, Play stopped, with L_LandCity open; then save the level. Safe to run again."""
import unreal

REPO = r"D:\Projects\atlantismashup"
DIR = REPO + r"\game\maps\landcity"
DEST = "/Game/Props/LandCity"
tools = unreal.AssetToolsHelpers.get_asset_tools()
lib = unreal.MaterialEditingLibrary
noise = unreal.load_asset(f"{DEST}/T_LandCity_Detail")


def liquid(name, dark, bright, size, speed, glow):
    """Two colours mixed by two sheets of noise sliding over each other; unlit when it glows."""
    path = f"{DEST}/{name}"
    if unreal.EditorAssetLibrary.does_asset_exist(path):
        return unreal.load_asset(path)
    mat = tools.create_asset(name, DEST, unreal.Material, unreal.MaterialFactoryNew())

    def node(cls, x, y, **props):
        n = lib.create_material_expression(mat, cls, x, y)
        for k, v in props.items():
            n.set_editor_property(k, v)
        return n

    def link(a, b, pin, out=""):
        lib.connect_material_expressions(a, out, b, pin)

    wp = node(unreal.MaterialExpressionWorldPosition, -1200, 0)
    mask = node(unreal.MaterialExpressionComponentMask, -1000, 0, r=True, g=True, b=False, a=False)
    link(wp, mask, "")
    sheets = []
    for i, (scale, vx, vy) in enumerate(((size, speed, speed * 0.4), (size * 2.3, -speed * 0.6, speed * 0.8))):
        uv = node(unreal.MaterialExpressionMultiply, -800, i * 250, const_b=1.0 / scale)
        link(mask, uv, "A")
        pan = node(unreal.MaterialExpressionPanner, -620, i * 250, speed_x=vx, speed_y=vy)
        link(uv, pan, "Coordinate")
        sample = node(unreal.MaterialExpressionTextureSample, -450, i * 250, texture=noise,
                      sampler_type=unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR)
        link(pan, sample, "UVs")
        sheets.append(sample)
    both = node(unreal.MaterialExpressionMultiply, -250, 100)
    link(sheets[0], both, "A", "R")
    link(sheets[1], both, "B", "R")
    sharp = node(unreal.MaterialExpressionMultiply, -150, 100, const_b=3.0)
    link(both, sharp, "A")
    clamp = node(unreal.MaterialExpressionSaturate, -50, 100)
    link(sharp, clamp, "")
    a = node(unreal.MaterialExpressionConstant3Vector, -200, -200, constant=unreal.LinearColor(*dark, 1))
    b = node(unreal.MaterialExpressionConstant3Vector, -200, -80, constant=unreal.LinearColor(*bright, 1))
    mix = node(unreal.MaterialExpressionLinearInterpolate, 80, 0)
    link(a, mix, "A")
    link(b, mix, "B")
    link(clamp, mix, "Alpha")
    if glow:
        mat.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_UNLIT)
        out = node(unreal.MaterialExpressionMultiply, 250, 0, const_b=glow)
        link(mix, out, "A")
        lib.connect_material_property(out, "", unreal.MaterialProperty.MP_EMISSIVE_COLOR)
    else:
        lib.connect_material_property(mix, "", unreal.MaterialProperty.MP_BASE_COLOR)
        rough = node(unreal.MaterialExpressionConstant, 80, 250, r=0.25)
        lib.connect_material_property(rough, "", unreal.MaterialProperty.MP_ROUGHNESS)
    lib.recompile_material(mat)
    unreal.EditorAssetLibrary.save_asset(path, False)
    return mat


water = liquid("M_LC_River", (0.01, 0.09, 0.2), (0.12, 0.45, 0.65), 900.0, 0.05, 0.0)
lava = liquid("M_LC_Lava", (0.35, 0.015, 0.0), (1.0, 0.45, 0.03), 700.0, 0.025, 2.5)
rock = unreal.load_asset(f"{DEST}/M_LC_CraterRock")
if not rock:
    rock = tools.create_asset("M_LC_CraterRock", DEST, unreal.Material, unreal.MaterialFactoryNew())
    c = lib.create_material_expression(rock, unreal.MaterialExpressionConstant3Vector, -300, 0)
    c.set_editor_property("constant", unreal.LinearColor(0.06, 0.04, 0.035, 1))
    lib.connect_material_property(c, "", unreal.MaterialProperty.MP_BASE_COLOR)
    r = lib.create_material_expression(rock, unreal.MaterialExpressionConstant, -300, 200)
    r.set_editor_property("r", 0.95)
    lib.connect_material_property(r, "", unreal.MaterialProperty.MP_ROUGHNESS)
    lib.recompile_material(rock)
    unreal.EditorAssetLibrary.save_asset(f"{DEST}/M_LC_CraterRock", False)

shallow = unreal.load_asset(f"{DEST}/M_LC_Shallow")       # see-through, so that the feet and the bed show
if not shallow:
    shallow = tools.create_asset("M_LC_Shallow", DEST, unreal.Material, unreal.MaterialFactoryNew())
    shallow.set_editor_property("blend_mode", unreal.BlendMode.BLEND_TRANSLUCENT)
    shallow.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_UNLIT)
    c = lib.create_material_expression(shallow, unreal.MaterialExpressionConstant3Vector, -300, 0)
    c.set_editor_property("constant", unreal.LinearColor(0.06, 0.42, 0.45, 1))
    lib.connect_material_property(c, "", unreal.MaterialProperty.MP_EMISSIVE_COLOR)
    o = lib.create_material_expression(shallow, unreal.MaterialExpressionConstant, -300, 200)
    o.set_editor_property("r", 0.42)
    lib.connect_material_property(o, "", unreal.MaterialProperty.MP_OPACITY)
    lib.recompile_material(shallow)
    unreal.EditorAssetLibrary.save_asset(f"{DEST}/M_LC_Shallow", False)

ui = unreal.FbxImportUI()
for k, v in (("import_mesh", True), ("import_as_skeletal", False), ("import_materials", False), ("import_textures", False), ("import_animations", False)):
    ui.set_editor_property(k, v)
ui.static_mesh_import_data.set_editor_property("combine_meshes", True)
ui.static_mesh_import_data.set_editor_property("auto_generate_collision", False)
actors = {a.get_actor_label(): a for a in unreal.EditorLevelLibrary.get_all_level_actors()}
placed = []
for name, mats in (("Lake", [shallow]), ("Water", [water]), ("Lava", [lava]), ("Crater", [rock, lava])):
    t = unreal.AssetImportTask()
    for k, v in (("filename", rf"{DIR}\SM_landcity_{name}.fbx"), ("destination_path", DEST), ("destination_name", f"SM_LandCity_{name}"),
                 ("replace_existing", True), ("automated", True), ("save", True), ("options", ui)):
        t.set_editor_property(k, v)
    tools.import_asset_tasks([t])
    mesh = unreal.load_asset(f"{DEST}/SM_LandCity_{name}")
    for i, m in enumerate(mats):
        mesh.set_material(i, m)
    unreal.EditorAssetLibrary.save_asset(f"{DEST}/SM_LandCity_{name}", False)
    label = f"LC_{name}"
    a = actors.get(label) or unreal.EditorLevelLibrary.spawn_actor_from_class(unreal.StaticMeshActor, unreal.Vector(0, 0, 0))
    a.set_actor_label(label)
    c = a.static_mesh_component
    c.set_static_mesh(mesh)
    c.set_collision_profile_name("NoCollision")      # the walk map already keeps everyone out
    c.set_editor_property("can_ever_affect_navigation", False)
    c.set_cast_shadow(name == "Crater")
    b = mesh.get_bounds()
    placed.append((name, round(b.origin.x), round(b.origin.y), round(b.box_extent.x), round(b.box_extent.y), round(b.origin.z)))

# the smoke now rises from the crater (it was placed over tile 217, 213)
for k in range(9):
    a = actors.get(f"LC_Smoke_{k}")
    if a:
        at = a.get_actor_location()
        a.set_actor_location(unreal.Vector((217 + k * 1.6 - 128) * 100, (222 + k * 1.0 - 128) * 100, 2000.0 + k * 330), False, False)
# the portal to Water City at the lake's west end (World.PORTALS: tile 108, 116)
import json
base = json.load(open(DIR + r"\landcity_base.json"))
height = base[116 // 4][108 // 4] * 100.0          # level there: the lake's ground is flat
warp = unreal.load_asset(f"{DEST}/M_LC_Warp")
for label, shape, z, scale in (("LC_LakePortal", "Cylinder", 0.0, (2.4, 2.4, 0.04)), ("LC_LakePortalCentre", "Cylinder", 4.0, (1.4, 1.4, 0.04)),
                               ("LC_LakePortalLight", "Cone", 160.0, (1.0, 1.0, 2.6))):
    at = unreal.Vector((108 + 0.0 - 128) * 100.0, (116 - 128) * 100.0, height + z)
    a = actors.get(label) or unreal.EditorLevelLibrary.spawn_actor_from_class(unreal.StaticMeshActor, at)
    a.set_actor_label(label)
    a.set_actor_location(at, False, False)
    c = a.static_mesh_component
    c.set_static_mesh(unreal.load_asset(f"/Engine/BasicShapes/{shape}.{shape}"))
    c.set_material(0, water if label.endswith("Centre") else warp)
    c.set_collision_profile_name("NoCollision")
    c.set_editor_property("can_ever_affect_navigation", False)
    a.set_actor_scale3d(unreal.Vector(*scale))
# no trees standing in the lake
for label, a in actors.items():
    if label.startswith("LC_Tree"):
        at = a.get_actor_location()
        if ((at.x / 100 + 128 - 128) / 23.0) ** 2 + ((at.y / 100 + 128 - 116) / 17.0) ** 2 <= 1:
            a.destroy_actor()
result = placed
