"""Imports the underwater props, makes their materials and builds L_UnderwaterCity, then saves it.

Run inside the open editor (Output Log > Cmd box), with Play stopped:
    py "D:/Projects/atlantismashup/game/unreal_export/build_underwater_city.py"

Run build_underwater_props.py first (Blender). Safe to run again: it replaces what it made before
(actors named UC_*). The layout: an air bubble of CITY_RADIUS metres in the middle with shops and
townsfolk (the peace zone), and darker open water around it where the monsters will be. The peace
zone is only a look so far; nothing enforces it.
"""
import math
import os
import random

import unreal

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
SOURCE = os.path.join(REPO, "game", "props", "underwater")
MAP = "/Game/Maps/L_UnderwaterCity"
DIR = "/Game/Props/Underwater"
CITY_RADIUS = 28.0  # metres, as in build_underwater_props.py
SEA_HALF = 80.0     # the seabed reaches this far from the middle; beyond it nobody can walk
# Kept free of rocks and buildings: the start tile and where the underwater heroes were last saved.
KEEP_CLEAR = [(0, 0), (4, -5), (22, -6), (28, 19)]

MESHES = ["HouseRed", "HouseBlue", "Stall", "TownsfolkBlue", "TownsfolkRose", "Lamp", "Gate", "CityFloor",
          "BubbleRim", "BubbleDome", "Rock", "CoralPink", "CoralOrange", "CoralPurple", "Seaweed", "Bubbles"]
SOLID = {"HouseRed", "HouseBlue", "Stall", "TownsfolkBlue", "TownsfolkRose", "Lamp", "Rock",
         "CoralPink", "CoralOrange", "CoralPurple"}

assets = unreal.AssetToolsHelpers.get_asset_tools()
library = unreal.EditorAssetLibrary
editing = unreal.MaterialEditingLibrary


def import_file(filename, name, options=None):
    task = unreal.AssetImportTask()
    task.filename = os.path.join(SOURCE, filename)
    task.destination_path = DIR
    task.destination_name = name
    task.automated = True
    task.replace_existing = True
    task.save = True
    if options:
        task.options = options
    assets.import_asset_tasks([task])
    asset = library.load_asset(f"{DIR}/{name}")
    if asset is None:
        raise RuntimeError(f"Import failed: {filename}")
    return asset


def import_props():
    palette = import_file("underwater_palette.png", "T_Underwater_Palette")
    palette.set_editor_property("filter", unreal.TextureFilter.TF_NEAREST)
    palette.set_editor_property("mip_gen_settings", unreal.TextureMipGenSettings.TMGS_NO_MIPMAPS)
    library.save_loaded_asset(palette)
    meshes = {}
    for short in MESHES:
        ui = unreal.FbxImportUI()
        ui.import_mesh = True
        ui.import_as_skeletal = False
        ui.import_materials = False
        ui.import_textures = False
        ui.mesh_type_to_import = unreal.FBXImportType.FBXIT_STATIC_MESH
        ui.static_mesh_import_data.combine_meshes = True
        ui.static_mesh_import_data.auto_generate_collision = False
        ui.static_mesh_import_data.build_nanite = False
        mesh = import_file(f"SM_{short}.fbx", f"SM_{short}", ui)
        if short in SOLID:  # what you see is what you bump into
            body = mesh.get_editor_property("body_setup")
            body.set_editor_property("collision_trace_flag", unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
            library.save_loaded_asset(mesh)
        meshes[short] = mesh
    return palette, meshes


def new_material(name):
    path = f"{DIR}/{name}"
    if library.does_asset_exist(path):
        material = library.load_asset(path)
        editing.delete_all_material_expressions(material)
        return material
    return assets.create_asset(name, DIR, unreal.Material, unreal.MaterialFactoryNew())


def node(material, kind, x=-600, y=0, **properties):
    made = editing.create_material_expression(material, getattr(unreal, "MaterialExpression" + kind), x, y)
    for key, value in properties.items():
        made.set_editor_property(key, value)
    return made


def custom(material, code, inputs, components, y):
    """A small piece of shader code. inputs: name -> node."""
    pins = []
    for key in inputs:
        pin = unreal.CustomInput()
        pin.set_editor_property("input_name", key)
        pins.append(pin)
    made = node(material, "Custom", -300, y, code=code, inputs=pins,
                output_type=getattr(unreal.CustomMaterialOutputType, f"CMOT_FLOAT{components}"))
    for key, source in inputs.items():
        editing.connect_material_expressions(source, "", made, key)
    return made


def output(source, prop, pin=""):
    editing.connect_material_property(source, pin, getattr(unreal.MaterialProperty, "MP_" + prop))


def finish(material):
    editing.recompile_material(material)
    library.save_loaded_asset(material)
    return material


def palette_material(name, palette, move=None, shade=(1, 1, 1)):
    """Colour from the palette, a tint, and a little of its own light (there is no sky down here)."""
    material = new_material(name)
    sample = node(material, "TextureSample", -900, 0, texture=palette)
    tint = node(material, "VectorParameter", -900, 250, parameter_name="Tint",
                default_value=unreal.LinearColor(*shade, 1))
    glow = node(material, "ScalarParameter", -900, 450, parameter_name="Glow", default_value=0.1)
    colour = node(material, "Multiply", -600, 0)
    editing.connect_material_expressions(sample, "", colour, "A")
    editing.connect_material_expressions(tint, "", colour, "B")
    light = node(material, "Multiply", -400, 200)
    editing.connect_material_expressions(colour, "", light, "A")
    editing.connect_material_expressions(glow, "", light, "B")
    output(colour, "BASE_COLOR")
    output(light, "EMISSIVE_COLOR")
    output(node(material, "Constant", -400, 350, r=0.9), "ROUGHNESS")
    output(node(material, "Constant", -400, 420, r=0.1), "SPECULAR")
    if move:
        move(material)
    return finish(material)


def sway(material):
    inputs = {"P": node(material, "WorldPosition", -700, 600), "T": node(material, "Time", -700, 750)}
    code = ("float h = saturate(P.z / 300.0);"
            "return float3(sin(T * 1.3 + P.x * 0.011 + P.y * 0.013), cos(T + P.y * 0.01), 0) * h * h * 30.0;")
    output(custom(material, code, inputs, 3, 650), "WORLD_POSITION_OFFSET")


def rise(material):
    inputs = {"UV": node(material, "TextureCoordinate", -700, 600, coordinate_index=1),
              "O": node(material, "ObjectPositionWS", -700, 700), "T": node(material, "Time", -700, 800)}
    code = ("float z0 = UV.x * 500.0;"
            "float z = fmod(z0 + T * 70.0 + frac(dot(O.xy, float2(0.00137, 0.00291))) * 500.0, 500.0);"
            "return float3(sin(T * 2.0 + z0) * 7.0, 0, z - z0);")
    output(custom(material, code, inputs, 3, 650), "WORLD_POSITION_OFFSET")


def seabed_material():
    """Dim blue sand with slowly moving nets of light, which stop at the bubble: inside there is air."""
    material = new_material("M_UW_Seabed")
    inputs = {"P": node(material, "WorldPosition", -700, 0), "T": node(material, "Time", -700, 150)}
    base = ("float n = sin(P.x * 0.0021 + sin(P.y * 0.0017) * 2.0) * sin(P.y * 0.0026 + sin(P.x * 0.0011) * 2.0);"
            "float r = sin(P.x * 0.02 + P.y * 0.007 + sin(P.y * 0.004) * 3.0);"  # ripples in the sand
            "return lerp(float3(0.005, 0.024, 0.040), float3(0.014, 0.055, 0.068), saturate(n * 0.5 + 0.5))"
            " * (0.93 + 0.07 * r);")
    colour = custom(material, base, {"P": inputs["P"]}, 3, 0)
    caustics = ("float2 p = P.xy * 0.0125; float t = T * 0.7;"
                "float a = sin(p.x + t + sin(p.y * 1.3 - t * 0.7) * 1.4);"
                "float b = sin(p.y * 1.1 - t * 0.8 + sin(p.x * 0.9 + t) * 1.4);"
                "float c = pow(saturate(1.0 - abs(a + b) * 0.8), 5.0);"
                f"float outside = saturate((length(P.xy) - {CITY_RADIUS * 100:.0f}) / 300.0);"
                "return Base * 0.10 + float3(0.006, 0.036, 0.044) * c * outside;")
    output(colour, "BASE_COLOR")
    output(custom(material, caustics, {"P": inputs["P"], "T": inputs["T"], "Base": colour}, 3, 300),
           "EMISSIVE_COLOR")
    output(node(material, "Constant", -300, 500, r=0.95), "ROUGHNESS")
    output(node(material, "Constant", -300, 570, r=0.05), "SPECULAR")
    return finish(material)


def dome_material():
    """Nearly invisible from above, brighter at the edge, like the skin of a bubble."""
    material = new_material("M_UW_Dome")
    material.set_editor_property("blend_mode", unreal.BlendMode.BLEND_TRANSLUCENT)
    material.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_UNLIT)
    colour = node(material, "Constant3Vector", -500, 0, constant=unreal.LinearColor(0.35, 0.75, 0.9, 1))
    inputs = {"N": node(material, "VertexNormalWS", -700, 200), "V": node(material, "CameraVectorWS", -700, 300)}
    opacity = custom(material, "return 0.02 + 0.3 * pow(1.0 - saturate(dot(N, V)), 3.0);", inputs, 1, 250)
    output(colour, "EMISSIVE_COLOR")
    output(opacity, "OPACITY")
    return finish(material)


def instance(name, parent, glow, tint=(1, 1, 1)):
    path = f"{DIR}/{name}"
    made = library.load_asset(path) if library.does_asset_exist(path) else assets.create_asset(
        name, DIR, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
    editing.set_material_instance_parent(made, parent)
    editing.set_material_instance_scalar_parameter_value(made, "Glow", glow)
    editing.set_material_instance_vector_parameter_value(made, "Tint", unreal.LinearColor(*tint, 1))
    library.save_loaded_asset(made)
    return made


def actors():
    return unreal.get_editor_subsystem(unreal.EditorActorSubsystem)


def place(label, mesh, material, x, y, z=0.0, yaw=0.0, scale=1.0, solid=False, shadow=False):
    """x, y, z in metres."""
    actor = actors().spawn_actor_from_class(unreal.StaticMeshActor, unreal.Vector(x * 100, y * 100, z * 100),
                                            unreal.Rotator(roll=0, pitch=0, yaw=yaw))
    actor.set_actor_label("UC_" + label)
    actor.set_folder_path("Underwater/" + label.split("_")[0])
    actor.set_actor_scale3d(unreal.Vector(scale, scale, scale))
    component = actor.static_mesh_component
    component.set_static_mesh(mesh)
    component.set_material(0, material)
    component.set_collision_profile_name("BlockAll" if solid else "NoCollision")
    component.set_editor_property("cast_shadow", shadow)
    return actor


def polar(radius, degrees):
    return radius * math.cos(math.radians(degrees)), radius * math.sin(math.radians(degrees))


def clear_of(x, y, taken, space):
    if any(math.hypot(x - a, y - b) < space + 2.0 for a, b in KEEP_CLEAR):
        return False
    return all(math.hypot(x - a, y - b) >= space + other for a, b, other in taken)


def scatter(label, meshes, material, count, space, rng, scales, **kwargs):
    taken = scatter.taken
    placed = 0
    for _ in range(count * 40):
        if placed == count:
            break
        x, y = rng.uniform(-SEA_HALF + 3, SEA_HALF - 3), rng.uniform(-SEA_HALF + 3, SEA_HALF - 3)
        # Outside the bubble, and off the four roads that lead away from the gates.
        if math.hypot(x, y) < CITY_RADIUS + 4 or ((abs(x) < 4 or abs(y) < 4) and math.hypot(x, y) < 55):
            continue
        scale = rng.uniform(*scales)
        if not clear_of(x, y, taken, space * scale):
            continue
        place(f"{label}_{placed}", rng.choice(meshes), material, x, y, 0.0, rng.uniform(0, 360), scale, **kwargs)
        taken.append((x, y, space * scale))
        placed += 1


def build_level(meshes, materials):
    city, sea, shine, weed, bubble, seabed, dome = materials
    plane = library.load_asset("/Engine/BasicShapes/Plane")
    place("Seabed", plane, seabed, 0, 0, scale=1.0, solid=True).set_actor_scale3d(
        unreal.Vector(SEA_HALF * 2, SEA_HALF * 2, 1))

    place("City_Floor", meshes["CityFloor"], city, 0, 0)
    place("City_Rim", meshes["BubbleRim"], shine, 0, 0)
    place("City_Dome", meshes["BubbleDome"], dome, 0, 0)
    for k in range(4):
        x, y = polar(CITY_RADIUS, k * 90)
        gate = place(f"City_Gate_{k}", meshes["Gate"], city, x, y, yaw=k * 90)
        gate.static_mesh_component.set_collision_profile_name("NoCollision")

    for i, angle in enumerate((30, 60, 120, 150, 210, 240, 300, 330)):  # shops, doors to the middle
        x, y = polar(19.5, angle)
        place(f"Shop_{i}", meshes["HouseRed" if i % 2 else "HouseBlue"], city, x, y,
              yaw=angle + 180, solid=True, shadow=True)
    for i, angle in enumerate((45, 135, 225, 315)):  # market stalls with their keepers
        x, y = polar(11.0, angle)
        place(f"Stall_{i}", meshes["Stall"], city, x, y, yaw=angle + 180, solid=True, shadow=True)
        x, y = polar(11.8, angle)
        place(f"Npc_{i}", meshes["TownsfolkBlue" if i % 2 else "TownsfolkRose"], city, x, y,
              yaw=angle + 180, solid=True, shadow=True)
    for i, (radius, angle) in enumerate(((17, 14), (13, 104), (16, 193), (14, 262))):  # townsfolk out walking
        x, y = polar(radius, angle)
        place(f"Npc_{4 + i}", meshes["TownsfolkRose" if i % 2 else "TownsfolkBlue"], city, x, y,
              yaw=angle + 90, solid=True, shadow=True)
    for i, angle in enumerate(range(0, 360, 90)):
        for side in (-1, 1):
            x, y = polar(15.0, angle + side * 11)
            place(f"Lamp_{i}{'a' if side < 0 else 'b'}", meshes["Lamp"], city, x, y, solid=True, shadow=True)

    rng = random.Random(21)
    scatter.taken = []
    scatter("Rock", [meshes["Rock"]], sea, 46, 2.2, rng, (0.7, 2.1), solid=True, shadow=True)
    corals = [meshes["CoralPink"], meshes["CoralOrange"], meshes["CoralPurple"]]
    scatter("Coral", corals, sea, 60, 1.1, rng, (0.8, 1.8), solid=True)
    scatter("Weed", [meshes["Seaweed"]], weed, 80, 0.8, rng, (0.7, 1.6))
    scatter.taken = []  # bubbles rise among everything else
    scatter("Bubbles", [meshes["Bubbles"]], bubble, 34, 3.0, rng, (0.8, 1.3))


def light_level():
    existing = actors().get_all_level_actors()
    for actor in existing:
        if isinstance(actor, unreal.DirectionalLight):
            light = actor.light_component
            light.set_mobility(unreal.ComponentMobility.MOVABLE)
            light.set_editor_property("intensity", LandSun.intensity * 0.20)
            light.set_editor_property("light_color", unreal.Color(r=150, g=208, b=255, a=255))
            actor.set_actor_rotation(unreal.Rotator(roll=0, pitch=-62, yaw=35), False)
        elif isinstance(actor, unreal.SkyLight):
            light = actor.light_component
            light.set_mobility(unreal.ComponentMobility.MOVABLE)
            light.set_editor_property("light_color", unreal.Color(r=60, g=130, b=180, a=255))
    # Warm light under the bubble, so the city feels like it has air in it.
    lamp = actors().spawn_actor_from_class(unreal.PointLight, unreal.Vector(0, 0, 900), unreal.Rotator())
    lamp.set_actor_label("UC_CityLight")
    light = lamp.point_light_component
    light.set_mobility(unreal.ComponentMobility.MOVABLE)
    light.set_editor_property("intensity_units", unreal.LightUnits.UNITLESS)
    light.set_editor_property("intensity", 0.45)
    light.set_editor_property("use_inverse_squared_falloff", False)
    light.set_editor_property("light_falloff_exponent", 2.0)
    light.set_editor_property("attenuation_radius", CITY_RADIUS * 100 * 1.15)
    light.set_editor_property("light_color", unreal.Color(r=255, g=206, b=150, a=255))
    light.set_editor_property("cast_shadows", False)


class LandSun:
    intensity = 3.0


def read_land_sun():
    """The underwater sun is set relative to the one in LandCity."""
    world = library.load_asset("/Game/Maps/L_LandCity")
    for actor in unreal.GameplayStatics.get_all_actors_of_class(world, unreal.DirectionalLight):
        LandSun.intensity = actor.light_component.get_editor_property("intensity")


def main():
    levels = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    if levels.is_in_play_in_editor():
        raise RuntimeError("Stop Play first")
    palette, meshes = import_props()
    base = palette_material("M_UW_Props", palette)
    materials = (
        instance("MI_UW_City", base, 0.07, (0.52, 0.42, 0.31)),
        instance("MI_UW_Sea", base, 0.04, (0.34, 0.50, 0.66)),
        instance("MI_UW_Shine", base, 0.55, (0.55, 0.80, 0.90)),
        palette_material("M_UW_Seaweed", palette, sway, (0.45, 0.62, 0.70)),
        palette_material("M_UW_Bubbles", palette, rise, (0.55, 0.70, 0.80)),
        seabed_material(),
        dome_material(),
    )
    library.save_directory(DIR)
    read_land_sun()
    if not levels.load_level(MAP):
        raise RuntimeError("Could not open " + MAP)
    for actor in actors().get_all_level_actors():  # the old bare floor, and an earlier run of this script
        if actor.get_actor_label().startswith("UC_") or isinstance(actor, unreal.StaticMeshActor):
            actors().destroy_actor(actor)
    build_level(meshes, materials)
    light_level()
    levels.save_current_level()
    unreal.log(f"[underwater] built: {len(actors().get_all_level_actors())} actors, "
               f"LandCity sun {LandSun.intensity}")


main()
