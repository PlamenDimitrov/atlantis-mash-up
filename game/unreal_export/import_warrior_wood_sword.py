"""Imports the Warrior's grade 0 weapon, the wooden sword, from blender/warrior/grade0/main-weapon/.

Run in Unreal (Play stopped, or headless without -nullrhi: the material is compiled). Creates /Game/Items/Warrior/SKM_Warrior_Weapon_G0 with its 3 LODs, its palette
T_Warrior_WoodSword and material M_Warrior_WoodSword. HeroGear shows it when no weapon is worn; it is no item and adds no
damage. The gear material reads the palette's alpha as glow, so the palette gets an alpha of 0 here (the project's has none).
"""
import struct
import zlib

import unreal

ROOT = "D:/Projects/atlantismashup/"
SOURCE = ROOT + "blender/warrior/grade0/main-weapon/"
PALETTE = ROOT + "game/characters/warrior/gear/warrior_male_wood_sword_palette.png"
DEST = "/Game/Items/Warrior"
E = unreal.EditorAssetLibrary


def read_swatches(path, count=16):
    """The colours of an 8 bit RGB(A) palette strip, from its middle row."""
    data, at, packed = open(path, "rb").read(), 8, b""
    while at < len(data):
        size, kind = struct.unpack(">I4s", data[at:at + 8])
        if kind == b"IHDR":
            width, height, _, colour = struct.unpack(">IIBB", data[at + 8:at + 18])
        elif kind == b"IDAT":
            packed += data[at + 8:at + 8 + size]
        at += 12 + size
    step = {2: 3, 6: 4}[colour]
    raw, stride = zlib.decompress(packed), width * step
    before = bytearray(stride)
    for y in range(height // 2 + 1):
        start = y * (stride + 1)
        mode, row = raw[start], bytearray(raw[start + 1:start + 1 + stride])
        for x in range(stride):
            a = row[x - step] if x >= step else 0
            b = before[x]
            c = before[x - step] if x >= step else 0
            near = min((abs(b - c), 0, a), (abs(a - c), 1, b), (abs(a + b - 2 * c), 2, c))[2]
            row[x] = (row[x] + (0, a, b, (a + b) // 2, near)[mode]) & 255
        before = row
    return [tuple(before[int((k + .5) * width / count) * step:][:3]) for k in range(count)]


def write_palette(path, colours, cell=8):
    row = b"\0" + b"".join(bytes((*c, 0)) * cell for c in colours)
    chunk = lambda kind, body: struct.pack(">I", len(body)) + kind + body + struct.pack(">I", zlib.crc32(kind + body))
    with open(path, "wb") as out:
        out.write(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", cell * len(colours), cell, 8, 6, 0, 0, 0))
                  + chunk(b"IDAT", zlib.compress(row * cell, 9)) + chunk(b"IEND", b""))


def load(file, name, options=None):
    task = unreal.AssetImportTask()
    for key, value in (("filename", file), ("destination_path", DEST), ("destination_name", name),
                       ("replace_existing", True), ("automated", True), ("save", False)):
        task.set_editor_property(key, value)
    if options:
        task.set_editor_property("options", options)
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
    return unreal.load_asset(f"{DEST}/{name}")


write_palette(PALETTE, read_swatches(SOURCE + "palette.png"))
texture = load(PALETTE, "T_Warrior_WoodSword")
texture.set_editor_property("filter", unreal.TextureFilter.TF_NEAREST)
texture.set_editor_property("mip_gen_settings", unreal.TextureMipGenSettings.TMGS_NO_MIPMAPS)
E.save_loaded_asset(texture)
if not E.does_asset_exist(DEST + "/M_Warrior_WoodSword"):
    E.duplicate_asset(DEST + "/M_Warrior_Gear", DEST + "/M_Warrior_WoodSword")
material = unreal.load_asset(DEST + "/M_Warrior_WoodSword")
samples = [n for n in unreal.MaterialEditingLibrary.get_material_expressions(material) if isinstance(n, unreal.MaterialExpressionTextureSample)]
for node in samples:
    node.set_editor_property("texture", texture)
unreal.MaterialEditingLibrary.recompile_material(material)
E.save_loaded_asset(material)

options = unreal.FbxImportUI()
for key, value in (("import_mesh", True), ("import_as_skeletal", True), ("automated_import_should_detect_type", False),
                   ("mesh_type_to_import", unreal.FBXImportType.FBXIT_SKELETAL_MESH), ("import_materials", False),
                   ("import_textures", False), ("import_animations", False),
                   ("skeleton", unreal.load_asset("/Game/Characters/Mannequins/Meshes/SK_Mannequin"))):
    options.set_editor_property(key, value)
mesh = load(SOURCE + "warrior_male_weapon_g0.fbx", "SKM_Warrior_Weapon_G0", options)
editor = unreal.get_editor_subsystem(unreal.SkeletalMeshEditorSubsystem)
for lod, size in ((1, .5), (2, .25)):
    assert editor.import_lod(mesh, lod, f"{SOURCE}warrior_male_weapon_g0_lod{lod}.fbx") == lod
    properties = dict(editor.get_lod_properties(mesh, lod))
    properties["ScreenSize"] = f"(Default={size:.6f})"
    editor.set_lod_properties(mesh, lod, properties)
slots = [s.copy() for s in mesh.materials]
for slot in slots:
    slot.material_interface = material
mesh.set_editor_property("materials", slots)
assert E.save_loaded_asset(mesh)
box = lambda m: [round(c) for v in (m.get_bounds().origin, m.get_bounds().box_extent) for c in (v.x, v.y, v.z)]
SWORD = (len(samples), mesh.skeleton.get_name(), [editor.get_num_verts(mesh, i) for i in range(editor.get_lod_count(mesh))],
         [s.material_interface.get_name() for s in mesh.materials], "bounds", box(mesh),
         "g1", box(unreal.load_asset(DEST + "/SKM_Warrior_Weapon_G1")))
unreal.log(f"SWORDRESULT {SWORD}")
str(SWORD)
