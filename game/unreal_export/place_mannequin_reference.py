"""Places the Unreal default Mannequin (Manny) in L_LandCity as a human-size reference, then scales
SK_RifleMale so its height matches Manny. Only the actor is scaled; the rifle asset is not changed.

Run headless from the repository root (close L_LandCity in the editor first):

  "D:\\Program Files\\Unreal data\\UE_5.9\\Engine\\Binaries\\Win64\\UnrealEditor-Cmd.exe" "D:\\Projects\\atlantismashup\\unreal\\AtlantisMashUp\\AtlantisMashUp.uproject" -ExecutePythonScript="D:\\Projects\\atlantismashup\\game\\unreal_export\\place_mannequin_reference.py" -unattended -nop4 -nosplash -NullRHI

Re-running it replaces the reference actor and recomputes the rifle scale from the original size.
"""
import unreal

MAP_PATH = "/Game/Maps/L_LandCity"
MANNEQUIN = "/Game/Characters/Mannequins/Meshes/SKM_Manny_Simple"
REF_LABEL = "Ref_Mannequin_Manny"
RIFLE_LABEL = "SK_RifleMale"
REF_LOCATION = unreal.Vector(-600.0, 0.0, 0.0)
RIFLE_ORIGINAL_SCALE = 1.0  # the rifle was placed at scale 1


def bounds_height(actor):
    origin, extent = actor.get_actor_bounds(False)
    return 2.0 * extent.z


def find_actor(sub, label):
    for actor in sub.get_all_level_actors():
        if actor.get_actor_label() == label:
            return actor
    return None


def main():
    editor = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
    world = editor.get_editor_world()
    if world is None or world.get_name() != "L_LandCity":
        unreal.EditorLoadingAndSavingUtils.load_map(MAP_PATH)

    sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    rifle = find_actor(sub, RIFLE_LABEL)
    if rifle is None:
        raise RuntimeError(f"No actor labelled {RIFLE_LABEL}")

    old_ref = find_actor(sub, REF_LABEL)
    if old_ref is not None:
        sub.destroy_actor(old_ref)

    mesh = unreal.EditorAssetLibrary.load_asset(MANNEQUIN)
    if not isinstance(mesh, unreal.SkeletalMesh):
        raise RuntimeError(f"{MANNEQUIN} is not a skeletal mesh")
    ref = sub.spawn_actor_from_class(unreal.SkeletalMeshActor, REF_LOCATION, unreal.Rotator(0.0, 0.0, 0.0))
    ref.set_actor_label(REF_LABEL)
    ref.skeletal_mesh_component.set_skeletal_mesh_asset(mesh)

    human_h = bounds_height(ref)
    rifle.set_actor_scale3d(unreal.Vector(RIFLE_ORIGINAL_SCALE, RIFLE_ORIGINAL_SCALE, RIFLE_ORIGINAL_SCALE))
    rifle_h = bounds_height(rifle)
    s = human_h / rifle_h
    rifle.set_actor_scale3d(unreal.Vector(s, s, s))
    unreal.log(f"SIZE mannequin_h={human_h:.1f} rifle_h_before={rifle_h:.1f} rifle_scale={s:.3f} rifle_h_after={bounds_height(rifle):.1f}")

    saved = unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
    unreal.log(f"SAVE_DIRTY {saved}")


main()
