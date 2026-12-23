"""Imports the welcome fountain of Land City (blender/props/welcome-fountain/) into /Game/Props/WelcomeFountain/.
Run in the open editor, Play stopped; place_welcome_fountain.py then puts it in the level.
Ball: rolls slowly in all directions (BP_WelcomeBall). Water: the six jets flow by the material. LOD0 and the hand-made far model as LOD1. No collision:
the walk map blocks the tiles."""
import os
import unreal

SOURCE = r"D:\Projects\atlantismashup\blender\props\welcome-fountain"
DEST = "/Game/Props/WelcomeFountain"
TURN = 9.0          # degrees a second the rolling axis swings round
ROLL = 16.0         # degrees a second the ball rolls over the top
FLOW = -0.9         # pictures a second, downwards
E, L = unreal.EditorAssetLibrary, unreal.MaterialEditingLibrary
MP = unreal.MaterialProperty
tools = unreal.AssetToolsHelpers.get_asset_tools()
meshes = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)


def load(file, name, options=None):
    task = unreal.AssetImportTask()
    for key, value in (("filename", os.path.join(SOURCE, file)), ("destination_path", DEST), ("destination_name", name),
                       ("replace_existing", True), ("automated", True), ("save", False)):
        task.set_editor_property(key, value)
    if options:
        task.set_editor_property("options", options)
    tools.import_asset_tasks([task])
    asset = unreal.load_asset(f"{DEST}/{name}")
    if not asset:
        raise RuntimeError(f"Unable to import {file}")
    return asset


def material(name, picture, glow, flows):
    path = f"{DEST}/M_{name}"
    if E.does_asset_exist(path):
        return unreal.load_asset(path)
    m = tools.create_asset(f"M_{name}", DEST, unreal.Material, unreal.MaterialFactoryNew())

    def node(kind, x, y, **props):
        n = L.create_material_expression(m, getattr(unreal, "MaterialExpression" + kind), x, y)
        for k, v in props.items():
            n.set_editor_property(k, v)
        return n
    base = node("TextureSample", -500, 0, texture=picture)
    L.connect_material_property(base, "RGB", MP.MP_BASE_COLOR)
    if flows:       # only the left 28 % of the picture, the jets, slides
        place = node("TextureCoordinate", -1500, 0)
        slide = node("Panner", -1200, 150, speed_x=0.0, speed_y=FLOW)
        across = node("ComponentMask", -1300, 350, r=True, g=False, b=False, a=False)
        jet = node("If", -1050, 350, const_b=0.285)
        one, zero = node("Constant", -1250, 500, r=1.0), node("Constant", -1250, 580, r=0.0)
        mix = node("LinearInterpolate", -800, 50)
        for a, pin_a, b, pin_b in ((place, "", slide, "Coordinate"), (place, "", across, ""), (across, "", jet, "A"), (zero, "", jet, "A > B"),
                                   (zero, "", jet, "A == B"), (one, "", jet, "A < B"), (place, "", mix, "A"), (slide, "", mix, "B"),
                                   (jet, "", mix, "Alpha"), (mix, "", base, "UVs")):
            if not L.connect_material_expressions(a, pin_a, b, pin_b):
                raise RuntimeError(f"No pin {pin_b}")
    if glow:
        mask, light = node("TextureSample", -500, 300, texture=glow), node("Multiply", -200, 200)
        L.connect_material_expressions(base, "RGB", light, "A")
        L.connect_material_expressions(mask, "R", light, "B")
        L.connect_material_property(light, "", MP.MP_EMISSIVE_COLOR)
    for value, where, y in ((0.35 if flows else 0.6, MP.MP_ROUGHNESS, 450), (0.3, MP.MP_SPECULAR, 550)):
        L.connect_material_property(node("Constant", -200, y, r=value), "", where)
    L.recompile_material(m)
    return m


report = []
for part in ("ball", "basin", "water"):
    label = "Fountain" + part.capitalize()
    pictures = [load(f"fountain_{part}{end}.png", f"T_{label}{tag}") for end, tag in (("", ""), ("_glow", "_Glow")) if part != "water" or not end]
    options = unreal.FbxImportUI()
    for k, v in (("import_mesh", True), ("import_as_skeletal", False), ("import_materials", False), ("import_textures", False),
                 ("import_animations", False), ("mesh_type_to_import", unreal.FBXImportType.FBXIT_STATIC_MESH)):
        options.set_editor_property(k, v)
    data = options.get_editor_property("static_mesh_import_data")
    for k, v in (("combine_meshes", True), ("auto_generate_collision", False), ("generate_lightmap_u_vs", False),
                 ("normal_import_method", unreal.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS)):
        data.set_editor_property(k, v)
    mesh = load(f"fountain_{part}.fbx", f"SM_{label}", options)
    if meshes.import_lod(mesh, 1, os.path.join(SOURCE, f"fountain_{part}_lod2.fbx")) < 0:
        raise RuntimeError(f"No far model for {part}")
    meshes.set_lod_screen_sizes(mesh, [1.0, 0.2])
    paint = material(label, pictures[0], pictures[1] if len(pictures) > 1 else None, part == "water")
    for slot in range(len(mesh.get_editor_property("static_materials"))):
        mesh.set_material(slot, paint)
    size = mesh.get_bounds().box_extent
    report.append((part, [mesh.get_num_triangles(i) for i in range(mesh.get_num_lods())], [round(v * 2) for v in (size.x, size.y, size.z)],
                   len(mesh.get_editor_property("static_materials"))))

# the ball as an actor that rolls by itself: over the top around its own axis, while that axis swings round, so in the end every side comes up
path = f"{DEST}/BP_WelcomeBall"
if not E.does_asset_exist(path):
    factory = unreal.BlueprintFactory()
    factory.set_editor_property("parent_class", unreal.StaticMeshActor)
    tools.create_asset("BP_WelcomeBall", DEST, unreal.Blueprint, factory)
blueprint = unreal.load_asset(path)
ball = unreal.load_asset(f"{DEST}/SM_FountainBall")
middle = ball.get_bounds().origin          # the model's own origin is on the ground
subs = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
lib = unreal.SubobjectDataBlueprintFunctionLibrary


def turners():
    found = {}
    for handle in subs.k2_gather_subobject_data_for_blueprint(blueprint):
        one = lib.get_object(lib.get_data(handle))
        if isinstance(one, unreal.RotatingMovementComponent):
            found[one.get_name()] = one
    return list(found.values())


while len(turners()) < 2:
    root = subs.k2_gather_subobject_data_for_blueprint(blueprint)[0]
    handle, why = subs.add_new_subobject(unreal.AddNewSubobjectParams(parent_handle=root, new_class=unreal.RotatingMovementComponent, blueprint_context=blueprint))
    if not str(why) == "":
        raise RuntimeError(str(why))
for one, rate, own in zip(turners(), (unreal.Rotator(roll=0, pitch=0, yaw=TURN), unreal.Rotator(roll=ROLL, pitch=0, yaw=0)), (False, True)):
    one.set_editor_property("rotation_rate", rate)
    one.set_editor_property("rotation_in_local_space", own)
    one.set_editor_property("pivot_translation", middle)
unreal.BlueprintEditorLibrary.compile_blueprint(blueprint)
body = unreal.get_default_object(blueprint.generated_class()).static_mesh_component
body.set_mobility(unreal.ComponentMobility.MOVABLE)
body.set_static_mesh(ball)
body.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
unreal.BlueprintEditorLibrary.compile_blueprint(blueprint)
report.append(("ball", str(middle), str(ball.get_bounds().box_extent), [(str(t.get_editor_property("rotation_rate")), t.get_editor_property("rotation_in_local_space")) for t in turners()]))
E.save_directory(DEST, only_if_is_dirty=False)
str(report)
