"""Renders every item (/Game/Items/<Hero>/SKM_<Hero>_<Slot>_G<grade>) to a 1024 px PNG (colour on black, and a white silhouette):
game/characters/<hero>/gear/images/<code>_colour.png and <code>_mask.png; cut_item_images.py joins them into <code>.png (the item codes of the server). Run in the open editor, Play stopped.
Then upload them with upload_item_images.py. Set ONLY = "rifle_weapon_g1" before exec to render a single item."""
import os

import unreal

REPO = r"D:\Projects\atlantismashup"
HEROES = [("rifle", "Rifle"), ("mage", "Mage"), ("warrior", "Warrior"), ("medic", "Medic")]
SLOTS = ["Helm", "Armor", "Gloves", "Pants", "Boots", "Weapon"]
SIZE = 1024
Z = 30000.0

world = unreal.EditorLevelLibrary.get_editor_world()
lib = unreal.EditorAssetLibrary
for stray in unreal.EditorLevelLibrary.get_all_level_actors():      # leftovers of an earlier run
    if stray.get_actor_location().z > Z - 2000:
        stray.destroy_actor()
fogs = [a.get_editor_property("component") for a in unreal.EditorLevelLibrary.get_all_level_actors() if isinstance(a, unreal.ExponentialHeightFog)]
for f in fogs:      # fog is not a mesh, so the show-only list does not hide it
    f.set_visibility(False)
rt = unreal.RenderingLibrary.create_render_target2d(world, SIZE, SIZE, unreal.TextureRenderTargetFormat.RTF_RGBA8)
light = unreal.EditorLevelLibrary.spawn_actor_from_class(unreal.DirectionalLight, unreal.Vector(0, 0, Z + 500), unreal.Rotator(0, -35, -60))
light.get_editor_property("light_component").set_editor_property("intensity", 4.0)
white = unreal.load_asset("/Engine/EngineMaterials/EmissiveMeshMaterial")
made = []
for src, folder in HEROES:
    for slot in SLOTS:
        for grade in (0, 1):
            code = f"{src}_{slot.lower()}_g{grade}"
            if "ONLY" in globals() and code != ONLY:
                continue
            path = f"/Game/Items/{folder}/SKM_{folder}_{slot}_G{grade}"
            if not lib.does_asset_exist(path):
                continue
            mesh = lib.load_asset(path)
            b = mesh.get_bounds()
            actor = unreal.EditorLevelLibrary.spawn_actor_from_class(unreal.SkeletalMeshActor, unreal.Vector(0, 0, Z), unreal.Rotator(0, 0, 0))
            actor.skeletal_mesh_component.set_editor_property("skeletal_mesh_asset", mesh)
            centre = unreal.Vector(b.origin.x, b.origin.y, b.origin.z + Z)
            cap = unreal.EditorLevelLibrary.spawn_actor_from_class(unreal.SceneCapture2D, unreal.Vector(centre.x, centre.y + 600, centre.z), unreal.Rotator(0, 0, -90))
            cc = cap.capture_component2d
            cc.set_editor_property("projection_type", unreal.CameraProjectionMode.ORTHOGRAPHIC)
            cc.set_editor_property("ortho_width", max(b.box_extent.x, b.box_extent.z) * 2.0 * 1.15)
            cc.set_editor_property("texture_target", rt)
            cc.set_editor_property("capture_source", unreal.SceneCaptureSource.SCS_FINAL_COLOR_LDR)
            cc.set_editor_property("primitive_render_mode", unreal.SceneCapturePrimitiveRenderMode.PRM_USE_SHOW_ONLY_LIST)
            cc.show_only_component(actor.skeletal_mesh_component)
            cc.capture_scene()
            out_dir = rf"{REPO}\game\characters\{src}\gear\images"
            os.makedirs(out_dir, exist_ok=True)
            unreal.RenderingLibrary.export_render_target(world, rt, out_dir, f"{code}_colour.png")
            # Second pass: the same view in plain white, the silhouette that becomes the alpha (see cut_item_images.py).
            comp = actor.skeletal_mesh_component
            for i in range(comp.get_num_materials()):
                comp.set_material(i, white)
            cc.clear_show_only_components()
            cc.show_only_component(comp)
            cc.capture_scene()
            unreal.RenderingLibrary.export_render_target(world, rt, out_dir, f"{code}_mask.png")
            cap.destroy_actor()
            actor.destroy_actor()
            made.append(code)
light.destroy_actor()
for f in fogs:
    f.set_visibility(True)
made
