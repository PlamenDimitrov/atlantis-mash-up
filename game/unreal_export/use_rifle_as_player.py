"""Makes the player character use SK_RifleMale instead of the default Mannequin.

Changes BP_TopDownCharacter's Mesh component (the one the game mode spawns as the player):
  - skeletal mesh: SKM_Manny_Simple -> rifle_male_LOD0 (the rifle skeleton)
  - animation: the Manny Animation Blueprint is cleared; rifle_male_idle loops instead
  - transform (location, rotation, scale) is kept as the template has it

Run headless from the repository root (close the editor first, or the Blueprint save is blocked):

  "D:\\Program Files\\Unreal data\\UE_5.9\\Engine\\Binaries\\Win64\\UnrealEditor-Cmd.exe" "D:\\Projects\\atlantismashup\\unreal\\AtlantisMashUp\\AtlantisMashUp.uproject" -ExecutePythonScript="D:\\Projects\\atlantismashup\\game\\unreal_export\\use_rifle_as_player.py" -unattended -nop4 -nosplash -NullRHI

Re-running it is safe. It logs the values it reads back after saving.
"""
import unreal

BP = "/Game/TopDown/Blueprints/BP_TopDownCharacter"
BP_CLASS = BP + ".BP_TopDownCharacter_C"
RIFLE_MESH = "/Game/Characters/RifleMale/rifle_male_LOD0"
RIFLE_IDLE = "/Game/Characters/RifleMale/rifle_male_idle"


def main():
    bp_asset = unreal.EditorAssetLibrary.load_asset(BP)
    if bp_asset is None:
        raise RuntimeError(f"Cannot load {BP}")
    mesh_asset = unreal.EditorAssetLibrary.load_asset(RIFLE_MESH)
    idle = unreal.EditorAssetLibrary.load_asset(RIFLE_IDLE)
    if not isinstance(mesh_asset, unreal.SkeletalMesh) or not isinstance(idle, unreal.AnimSequence):
        raise RuntimeError("Rifle mesh or idle animation is missing; run rifle_animate_and_light.py first")

    char_cls = unreal.load_class(None, BP_CLASS)
    cdo = unreal.get_default_object(char_cls)
    mesh = cdo.get_editor_property("mesh")
    mesh.set_skeletal_mesh_asset(mesh_asset)
    mesh.set_editor_property("anim_class", None)
    mesh.set_editor_property("animation_mode", unreal.AnimationMode.ANIMATION_SINGLE_NODE)
    mesh.set_editor_property("animation_data", unreal.SingleAnimationPlayData(anim_to_play=idle, saved_looping=True, saved_playing=True))
    unreal.log("CHANGED BP_TopDownCharacter mesh component")

    # Recompile so the generated class picks up the new component, then save.
    unreal.BlueprintEditorLibrary.compile_blueprint(bp_asset)
    saved_bp = unreal.EditorAssetLibrary.save_asset(BP)
    unreal.log(f"SAVE_BP {saved_bp}")

    # Read back from the reloaded class to confirm the change persisted.
    reloaded = unreal.get_default_object(unreal.load_class(None, BP_CLASS))
    m = reloaded.get_editor_property("mesh")
    asset = m.get_editor_property("skeletal_mesh_asset")
    unreal.log(f"VERIFY_MESH {asset.get_path_name() if asset else None}")
    unreal.log(f"VERIFY_ANIM_MODE {m.get_editor_property('animation_mode')}")


main()
