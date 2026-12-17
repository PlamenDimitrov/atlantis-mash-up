"""Adds warm point lights over the characters in L_LandCity and sets up a minimap capture.

Run inside the open editor so you can see the result (Output Log > Cmd box):
    py "D:/Projects/atlantismashup/game/unreal_export/setup_land_city.py"

Or headless, without saving anything (the map is only loaded and changed in memory):
    UnrealEditor-Cmd.exe <project> -ExecutePythonScript="...\\setup_land_city.py" -unattended -nop4 -nosplash -NullRHI

The script does not save the map. Review the result, then save the level (Ctrl+S) yourself.

Minimap: the capture is a top-down orthographic camera that renders into the render target
/Game/UI/Minimap/RT_Minimap. It shows the WHOLE map. Fog of war (only revealed areas shown) needs
Blueprint steps; see the fog section in ROADMAP.md (M2b).
"""
import unreal

MAP = "/Game/Maps/L_LandCity"
MINIMAP_DIR = "/Game/UI/Minimap"
RT_NAME = "RT_Minimap"
RT_SIZE = 1024
MAP_WIDTH = 25600.0  # ground plane: 100 uu plane x scale 256


def load_map():
    """Switch to the map only if it is not already open, so unsaved work in another map is not lost."""
    editor = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
    world = editor.get_editor_world()
    if world is None or world.get_name() != "L_LandCity":
        unreal.EditorLoadingAndSavingUtils.load_map(MAP)
    return editor.get_editor_world()


def add_warm_point_lights():
    """Two warm point lights, one over each character, so both are lit at night and under the sun."""
    spots = [
        ("Light_Medic", unreal.Vector(-300.0, 0.0, 450.0)),
        ("Light_Warrior", unreal.Vector(300.0, 0.0, 450.0)),
    ]
    for label, loc in spots:
        light = unreal.EditorLevelLibrary.spawn_actor_from_class(
            unreal.PointLight, loc, unreal.Rotator(0.0, 0.0, 0.0))
        light.set_actor_label(label)
        comp = light.point_light_component
        comp.set_editor_property("intensity", 4000.0)
        comp.set_editor_property("light_color", unreal.Color(r=255, g=214, b=170, a=255))
        comp.set_editor_property("attenuation_radius", 1500.0)
        comp.set_editor_property("cast_shadows", True)
        unreal.log(f"Added {label} at {loc}")


def ensure_render_target():
    path = f"{MINIMAP_DIR}/{RT_NAME}"
    if unreal.EditorAssetLibrary.does_asset_exist(path):
        return unreal.EditorAssetLibrary.load_asset(path)
    tools = unreal.AssetToolsHelpers.get_asset_tools()
    factory_cls = getattr(unreal, "TextureRenderTargetFactoryNew", None) or getattr(unreal, "TextureRenderTarget2DFactoryNew", None)
    if factory_cls is None:
        raise RuntimeError("No render target factory in this Unreal build; create RT_Minimap by hand: Content Browser > Texture > Render Target.")
    rt = tools.create_asset(RT_NAME, MINIMAP_DIR, unreal.TextureRenderTarget2D, factory_cls())
    rt.set_editor_property("size_x", RT_SIZE)
    rt.set_editor_property("size_y", RT_SIZE)
    unreal.EditorAssetLibrary.save_asset(path)
    unreal.log(f"Created {path}")
    return rt


def add_minimap_capture(rt):
    """Top-down orthographic capture over the map centre, drawing into the render target."""
    existing = [a for a in unreal.EditorLevelLibrary.get_all_level_actors()
                if a.get_actor_label() == "MinimapCapture"]
    for a in existing:
        unreal.EditorLevelLibrary.destroy_actor(a)

    actor = unreal.EditorLevelLibrary.spawn_actor_from_class(
        unreal.SceneCapture2D, unreal.Vector(0.0, 0.0, 6000.0), unreal.Rotator(-90.0, 0.0, 0.0))
    actor.set_actor_label("MinimapCapture")
    comp = actor.get_component_by_class(unreal.SceneCaptureComponent2D)
    comp.set_editor_property("projection_type", unreal.CameraProjectionMode.ORTHOGRAPHIC)
    comp.set_editor_property("ortho_width", MAP_WIDTH)
    comp.set_editor_property("capture_source", unreal.SceneCaptureSource.SCS_FINAL_COLOR_LDR)
    comp.set_editor_property("texture_target", rt)
    comp.set_editor_property("capture_every_frame", True)
    unreal.log("Added MinimapCapture (top-down, orthographic, whole map)")


def main():
    load_map()
    add_warm_point_lights()
    rt = ensure_render_target()
    add_minimap_capture(rt)
    unreal.log("Done. Check the viewport, then save the level (Ctrl+S).")


main()
