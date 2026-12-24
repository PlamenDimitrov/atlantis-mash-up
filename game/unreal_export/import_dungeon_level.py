"""Imports the pieces of The Under-Labyrinth (build_dungeon_level.py, export_dungeon_level.py) and makes their materials.
Run in the open editor, Play stopped. Creates /Game/Props/Dungeon. No level is opened: that is build_level_dungeon.py."""
import glob
import os

import unreal

MAP = globals().get("MAP", "dungeon")          # or "meridian" (build_meridian_level.py)
PRE, DEST = {"dungeon": ("UL", "/Game/Props/Dungeon"), "meridian": ("MD", "/Game/Props/Meridian"), "cinderforum": ("CF", "/Game/Props/CinderForum"),
             "ravnsfjord": ("RF", "/Game/Props/Ravnsfjord"), "hinokawa": ("HK", "/Game/Props/Hinokawa"),
             "skyarena": ("SA", "/Game/Props/SkyArena"), "watercity2": ("PT", "/Game/Props/PortMercyLand")}[MAP]
DIR = r"D:\Projects\atlantismashup\game\maps" + "\\" + MAP
tools = unreal.AssetToolsHelpers.get_asset_tools()
lib = unreal.MaterialEditingLibrary
E = unreal.EditorAssetLibrary


def task(filename, name, options=None):
    t = unreal.AssetImportTask()
    for k, v in (("filename", filename), ("destination_path", DEST), ("destination_name", name), ("replace_existing", True), ("automated", True), ("save", True)):
        t.set_editor_property(k, v)
    if options:
        t.set_editor_property("options", options)
    tools.import_asset_tasks([t])


task(DIR + "\\" + MAP + "_surfaces.png", f"T_{PRE}_Surfaces")
tex = unreal.load_asset(DEST + f"/T_{PRE}_Surfaces")

# painted colour x painted light; a part shows without any lamp, so the level needs only one weak sun for the heroes' shadows
LEVEL = f"M_{PRE}_Level"
mat = unreal.load_asset(f"{DEST}/{LEVEL}") if E.does_asset_exist(f"{DEST}/{LEVEL}") else tools.create_asset(LEVEL, DEST, unreal.Material, unreal.MaterialFactoryNew())
if mat:
    lib.delete_all_material_expressions(mat)

    def node(cls, x, y, **props):
        n = lib.create_material_expression(mat, cls, x, y)
        for k, v in props.items():
            n.set_editor_property(k, v)
        return n

    link = lambda a, out, b, pin: lib.connect_material_expressions(a, out, b, pin)
    sample = node(unreal.MaterialExpressionTextureSample, -700, 0, texture=tex)
    color = node(unreal.MaterialExpressionVertexColor, -700, 300)
    paint = node(unreal.MaterialExpressionMultiply, -450, 0)
    link(sample, "RGB", paint, "A")
    dark = node(unreal.MaterialExpressionPower, -580, 200, const_exponent=2.2)          # the importer brightens the painted light
    link(color, "", dark, "Base")
    link(dark, "", paint, "B")
    lib.connect_material_property(paint, "", unreal.MaterialProperty.MP_BASE_COLOR)
    own = node(unreal.MaterialExpressionScalarParameter, -700, 500, parameter_name="OwnLight", default_value=1.05)
    glow = node(unreal.MaterialExpressionScalarParameter, -700, 600, parameter_name="Glow", default_value=1.2)
    much = node(unreal.MaterialExpressionLinearInterpolate, -450, 450)          # alpha 1 plain, 0 glows
    link(glow, "", much, "A")
    link(own, "", much, "B")
    link(color, "A", much, "Alpha")
    out = node(unreal.MaterialExpressionMultiply, -250, 250)
    link(paint, "", out, "A")
    link(much, "", out, "B")
    lib.connect_material_property(out, "", unreal.MaterialProperty.MP_EMISSIVE_COLOR)
    rough = node(unreal.MaterialExpressionConstant, -450, 700, r=1.0)
    lib.connect_material_property(rough, "", unreal.MaterialProperty.MP_ROUGHNESS)
    spec = node(unreal.MaterialExpressionConstant, -450, 780, r=0.0)
    lib.connect_material_property(spec, "", unreal.MaterialProperty.MP_SPECULAR)
    lib.recompile_material(mat)
    E.save_asset(f"{DEST}/{LEVEL}", False)
# the Styx: the same moving water as Land City's river, darker and with its own light
code = open(r"D:\Projects\atlantismashup\game\unreal_export\import_liquids.py").read()
noise = unreal.load_asset("/Game/Props/LandCity/T_LandCity_Detail")
exec(code[code.index("def liquid("):code.index("water = liquid(")])
if MAP in ("meridian", "ravnsfjord"):
    liquid(f"M_{PRE}_Canal", (0.004, 0.018, 0.040), (0.02, 0.10, 0.17), 900.0, 0.05, 0.35)
elif MAP == "cinderforum":
    liquid("M_CF_Lava", (0.30, 0.012, 0.0), (1.0, 0.24, 0.015), 700.0, 0.025, 0.9)
elif MAP == "hinokawa":
    liquid("M_HK_River", (0.0, 0.035, 0.05), (0.02, 0.30, 0.33), 900.0, 0.05, 0.5)
elif MAP == "dungeon":          # watercity2 has no liquid: the deep is painted
    liquid("M_UL_Styx", (0.0, 0.02, 0.035), (0.01, 0.13, 0.15), 900.0, 0.05, 0.3)
    liquid("M_UL_Lava", (0.30, 0.012, 0.0), (1.0, 0.24, 0.015), 700.0, 0.025, 0.9)
mats = {"SM_UL_Styx": DEST + "/M_UL_Styx", "SM_UL_Lava": DEST + "/M_UL_Lava", "SM_MD_Canal": DEST + "/M_MD_Canal", "SM_RF_Canal": DEST + "/M_RF_Canal", "SM_CF_Lava": DEST + "/M_CF_Lava",
        "SM_HK_River": DEST + "/M_HK_River"}

ui = unreal.FbxImportUI()
for k, v in (("import_mesh", True), ("import_as_skeletal", False), ("import_materials", False), ("import_textures", False), ("import_animations", False)):
    ui.set_editor_property(k, v)
ui.static_mesh_import_data.set_editor_property("combine_meshes", True)
ui.static_mesh_import_data.set_editor_property("auto_generate_collision", False)
ui.static_mesh_import_data.set_editor_property("vertex_color_import_option", unreal.VertexColorImportOption.REPLACE)
result = []
for file in sorted(glob.glob(DIR + r"\level\*.fbx"))[PART if "PART" in globals() else slice(None)]:
    name = os.path.splitext(os.path.basename(file))[0]
    task(file, name, ui)
    mesh = unreal.load_asset(f"{DEST}/{name}")
    mesh.set_material(0, unreal.load_asset(mats.get(name, f"{DEST}/{LEVEL}")))
    E.save_asset(f"{DEST}/{name}", False)
    result.append((name, mesh.get_num_triangles(0), len(mesh.get_editor_property("static_materials"))))
one = mesh
b = one.get_bounds()
result = (len(result), sum(r[1] for r in result), max(r[2] for r in result), str(b.origin), str(b.box_extent), unreal.EditorStaticMeshLibrary.has_vertex_colors(one))
