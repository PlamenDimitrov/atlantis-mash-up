"""Re-imports the male Rifle (mesh and idle animation) into /Game/Characters/RifleMale, plays the
idle animation on SK_RifleMale in L_LandCity, raises the Sun, adds a Sky Atmosphere, and saves the level.

Run headless from the repository root (close L_LandCity in the editor first):

  "D:\\Program Files\\Unreal data\\UE_5.9\\Engine\\Binaries\\Win64\\UnrealEditor-Cmd.exe" "D:\\Projects\\atlantismashup\\unreal\\AtlantisMashUp\\AtlantisMashUp.uproject" -ExecutePythonScript="D:\\Projects\\atlantismashup\\game\\unreal_export\\rifle_animate_and_light.py" -unattended -nop4 -nosplash -NullRHI

Every step logs what it did. The level is saved only at the end.
"""
import unreal

FBX = r"D:\Projects\atlantismashup\game\characters\rifle\rifle_male_LOD0.fbx"
DEST = "/Game/Characters/RifleMale"
MAP_PATH = "/Game/Maps/L_LandCity"
RIFLE_LABEL = "SK_RifleMale"
SUN_INTENSITY = 8.0          # lux-style value used with Sky Atmosphere
# unreal.Rotator takes (roll, pitch, yaw)
SUN_ROTATION = unreal.Rotator(0.0, -45.0, 30.0)


def import_fbx_mesh():
    options = unreal.FbxImportUI()
    options.set_editor_property("import_mesh", True)
    options.set_editor_property("import_as_skeletal", True)
    options.set_editor_property("import_animations", False)
    options.set_editor_property("import_materials", False)
    options.set_editor_property("import_textures", False)
    options.set_editor_property("create_physics_asset", True)
    task = unreal.AssetImportTask()
    task.set_editor_property("automated", True)
    task.set_editor_property("replace_existing", True)
    task.set_editor_property("filename", FBX)
    task.set_editor_property("destination_path", DEST)
    task.set_editor_property("destination_name", "rifle_male_LOD0")
    task.set_editor_property("save", True)
    task.set_editor_property("options", options)
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])


def import_idle_animation(mesh):
    """Imports the animation from the same FBX, bound to the mesh's skeleton."""
    options = unreal.FbxImportUI()
    options.set_editor_property("import_mesh", False)
    options.set_editor_property("import_animations", True)
    options.set_editor_property("mesh_type_to_import", unreal.FBXImportType.FBXIT_ANIMATION)
    options.set_editor_property("skeleton", mesh.skeleton)
    task = unreal.AssetImportTask()
    task.set_editor_property("automated", True)
    task.set_editor_property("replace_existing", True)
    task.set_editor_property("filename", FBX)
    task.set_editor_property("destination_path", DEST)
    task.set_editor_property("destination_name", "rifle_male_idle")
    task.set_editor_property("save", True)
    task.set_editor_property("options", options)
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])


def find_anim_and_mesh():
    anim = None
    mesh = None
    for path in unreal.EditorAssetLibrary.list_assets(DEST, recursive=False, include_folder=False):
        asset = unreal.EditorAssetLibrary.load_asset(path)
        if isinstance(asset, unreal.AnimSequence) and anim is None:
            anim = asset
        if isinstance(asset, unreal.SkeletalMesh) and mesh is None:
            mesh = asset
    return anim, mesh


def find_actor(sub, label):
    for actor in sub.get_all_level_actors():
        if actor.get_actor_label() == label:
            return actor
    return None


def play_idle(component, anim):
    """Make the idle clip the component's saved animation, so it plays in the editor and in Play.
    Sets the single-animation mode and the clip to play, then reads both back to confirm."""
    component.set_editor_property("animation_mode", unreal.AnimationMode.ANIMATION_SINGLE_NODE)
    play_data = unreal.SingleAnimationPlayData(anim_to_play=anim, saved_looping=True, saved_playing=True)
    component.set_editor_property("animation_data", play_data)
    mode = component.get_editor_property("animation_mode")
    data = component.get_editor_property("animation_data")
    unreal.log(f"Idle animation: mode={mode} clip={data.get_editor_property('anim_to_play').get_name()} looping={data.get_editor_property('saved_looping')}")


def set_sun(sub):
    sun = None
    for actor in sub.get_all_level_actors():
        if isinstance(actor, unreal.DirectionalLight):
            sun = actor
            break
    if sun is None:
        unreal.log_warning("No DirectionalLight in the level; sun not changed.")
        return
    sun.set_actor_rotation(SUN_ROTATION, False)
    comp = sun.get_component_by_class(unreal.DirectionalLightComponent)
    comp.set_editor_property("intensity", SUN_INTENSITY)
    unreal.log(f"Sun {sun.get_actor_label()}: intensity {SUN_INTENSITY}, rotation {SUN_ROTATION}")


def add_sky(sub):
    if find_actor(sub, "SkyAtmosphere_Land") is None:
        sky = sub.spawn_actor_from_class(unreal.SkyAtmosphere, unreal.Vector(0.0, 0.0, 0.0), unreal.Rotator(0.0, 0.0, 0.0))
        sky.set_actor_label("SkyAtmosphere_Land")
        unreal.log("Added SkyAtmosphere_Land")
    light = find_actor(sub, "SkyLight")
    if light:
        comp = light.get_component_by_class(unreal.SkyLightComponent)
        try:
            comp.recapture_sky()
            unreal.log("Recaptured the Sky Light")
        except Exception as e:
            unreal.log_warning(f"recapture_sky failed: {e}")


def main():
    editor = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
    world = editor.get_editor_world()
    if world is None or world.get_name() != "L_LandCity":
        unreal.EditorLoadingAndSavingUtils.load_map(MAP_PATH)

    import_fbx_mesh()
    mesh = unreal.EditorAssetLibrary.load_asset(f"{DEST}/rifle_male_LOD0")
    if not isinstance(mesh, unreal.SkeletalMesh):
        raise RuntimeError(f"No skeletal mesh at {DEST}/rifle_male_LOD0")
    import_idle_animation(mesh)
    anim = unreal.EditorAssetLibrary.load_asset(f"{DEST}/rifle_male_idle")
    if not isinstance(anim, unreal.AnimSequence):
        raise RuntimeError(f"No AnimSequence at {DEST}/rifle_male_idle; the animation import failed (see the log)")
    unreal.log(f"Imported {mesh.get_name()} and {anim.get_name()}")

    sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    actor = find_actor(sub, RIFLE_LABEL)
    if actor is None:
        raise RuntimeError(f"No actor labelled {RIFLE_LABEL} in L_LandCity")
    comp = actor.skeletal_mesh_component
    comp.set_skeletal_mesh_asset(mesh)
    play_idle(comp, anim)

    set_sun(sub)
    add_sky(sub)

    saved = unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
    unreal.log(f"SAVE_DIRTY {saved}")


main()
