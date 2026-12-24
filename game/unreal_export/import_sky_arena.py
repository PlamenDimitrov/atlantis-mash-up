"""The arena in the sky in the game: imports its pieces and pictures, makes the storm and builds /Game/Maps/L_SkyArena.
Run in the open editor, Play stopped, after export_sky_arena.py. Replaces everything in that level and saves it. Clouds and lightning move
in their materials alone: nothing ticks. The four phases of the lightning are the same in the bolts and in the clouds below."""
import os

import unreal

HERE = r"D:\Projects\atlantismashup\game\unreal_export"
MAP = "skyarena"
if globals().get("STORM_ONLY"):          # the materials and the level again, without the pieces
    PART = slice(0, 1)
exec(open(HERE + r"\import_dungeon_level.py").read().replace('"OwnLight", default_value=1.05', '"OwnLight", default_value=0.86'))          # pieces, painted picture and M_SA_Level
pieces = result
task(DIR + r"\skyarena_clouds.png", "T_SA_Clouds")
task(DIR + r"\skyarena_bolts.png", "T_SA_Bolts")
for n in ("T_SA_Clouds", "T_SA_Bolts"):
    t = unreal.load_asset(f"{DEST}/{n}")
    t.set_editor_property("srgb", False)
    E.save_asset(f"{DEST}/{n}", False)
FLASH = "#define FL(k) (step(frac(T/(6.0+k*1.7)+k*0.31),0.055)*(0.35+0.65*step(0.45,frac(T*9.0+k*0.4))))\n"
CLOUD, F3, F1 = unreal.CustomMaterialOutputType.CMOT_FLOAT4, unreal.CustomMaterialOutputType.CMOT_FLOAT3, unreal.CustomMaterialOutputType.CMOT_FLOAT1


def material(name, blend, tex, code, params=(), wpo=None):
    """An unlit material from a few lines of shader: rgb the light, a the opacity; wpo moves the corners."""
    path = f"{DEST}/{name}"
    m = unreal.load_asset(path) if E.does_asset_exist(path) else tools.create_asset(name, DEST, unreal.Material, unreal.MaterialFactoryNew())
    lib.delete_all_material_expressions(m)
    m.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_UNLIT)
    m.set_editor_property("blend_mode", blend)
    m.set_editor_property("two_sided", True)
    new = lambda cls, x, y: lib.create_material_expression(m, cls, x, y)
    ins = [("T", new(unreal.MaterialExpressionTime, -900, 0)), ("P", new(unreal.MaterialExpressionWorldPosition, -900, 100)), ("U", new(unreal.MaterialExpressionTextureCoordinate, -900, 200))]
    pic = new(unreal.MaterialExpressionTextureObject, -900, 300)
    pic.set_editor_property("texture", unreal.load_asset(f"{DEST}/{tex}"))
    pic.set_editor_property("sampler_type", unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR)
    ins.append(("Tex", pic))
    for i, (p, v) in enumerate(params):
        q = new(unreal.MaterialExpressionScalarParameter, -900, 420 + i * 90)
        q.set_editor_property("parameter_name", p)
        q.set_editor_property("default_value", v)
        ins.append((p, q))

    def custom(text, kind, x, y, use):
        c = new(unreal.MaterialExpressionCustom, x, y)
        c.set_editor_property("code", FLASH + text)
        c.set_editor_property("output_type", kind)
        rows = []
        for n, _ in use:
            r = unreal.CustomInput()
            r.set_editor_property("input_name", n)
            rows.append(r)
        c.set_editor_property("inputs", rows)
        for n, e in use:
            assert lib.connect_material_expressions(e, "", c, n), (name, n)
        return c
    c = custom(code, CLOUD, -500, 0, ins)
    for pins, prop, y in (((True, True, True, False), unreal.MaterialProperty.MP_EMISSIVE_COLOR, 0), ((False, False, False, True), unreal.MaterialProperty.MP_OPACITY, 150)):
        k = new(unreal.MaterialExpressionComponentMask, -200, y)
        for n, v in zip("rgba", pins):
            k.set_editor_property(n, v)
        lib.connect_material_expressions(c, "", k, "")
        if prop == unreal.MaterialProperty.MP_EMISSIVE_COLOR or blend == unreal.BlendMode.BLEND_TRANSLUCENT:
            lib.connect_material_property(k, "", prop)
    if wpo:
        w = custom(wpo, F3, -500, 400, [i for i in ins if i[0] not in ("P", "Tex", "U")])
        lib.connect_material_property(w, "", unreal.MaterialProperty.MP_WORLD_POSITION_OFFSET)
    lib.recompile_material(m)
    E.save_asset(path, False)
    return m


def instance(parent, name, **values):
    path = f"{DEST}/{name}"
    m = unreal.load_asset(path) if E.does_asset_exist(path) else tools.create_asset(name, DEST, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
    lib.set_material_instance_parent(m, parent)
    for k, v in values.items():
        lib.set_material_instance_scalar_parameter_value(m, k, v)
    lib.update_material_instance(m)
    E.save_asset(path, False)
    return m


B = unreal.BlendMode
sea = material("M_SA_CloudSea", B.BLEND_OPAQUE, "T_SA_Clouds", """
float2 p = P.xy / 11000.0;
float a = Texture2DSample(Tex, TexSampler, p + T * float2(0.0042, 0.0026)).r;
float b = Texture2DSample(Tex, TexSampler, p * 2.1 - T * float2(0.0030, 0.0065)).g;
float c = Texture2DSample(Tex, TexSampler, p * 0.43 + T * float2(0.0016, -0.0012)).g;
float n = saturate(a * 0.55 + b * 0.45 + c * 0.75 - 0.45);
float3 col = lerp(float3(0.006, 0.010, 0.030), float3(0.060, 0.076, 0.130), n * n * (3.0 - 2.0 * n));
float hit = FL(0) * saturate(c * 3.0 - 1.6) + FL(1) * saturate(1.3 - c * 3.0) + FL(2) * saturate(b * 3.0 - 1.7) + FL(3) * saturate(a * 2.5 - 1.2);
col += float3(0.30, 0.42, 0.85) * hit * (0.25 + n) * 0.8;
return float4(col, 1.0);""")
drift = material("M_SA_Cloud", B.BLEND_TRANSLUCENT, "T_SA_Clouds", """
float way = frac(T * Speed / 26000.0 + Phase);
float d = Texture2DSample(Tex, TexSampler, U).b;
float e = Texture2DSample(Tex, TexSampler, U * 1.7 + T * 0.004).g;
float3 col = lerp(float3(0.035, 0.042, 0.075), float3(0.17, 0.20, 0.29), saturate(d * 0.9 + e * 0.5 - 0.25));
col += float3(0.25, 0.35, 0.7) * (FL(0) + FL(2)) * d * 0.5;
return float4(col, saturate(d * (0.65 + e * 0.7)) * Dense * saturate(sin(way * 3.14159) * 3.0));""",
                 (("Phase", 0), ("Dense", .8), ("Speed", 300)), "return float3(0.94, 0.34, 0.0) * (frac(T * Speed / 26000.0 + Phase) - 0.5) * 26000.0;")
bolt = material("M_SA_Bolt", B.BLEND_ADDITIVE, "T_SA_Bolts", """
float4 s = Texture2DSample(Tex, TexSampler, float2((U.x * 0.96 + 0.02 + Part) * 0.25, U.y));
float end = saturate(U.y * 8.0) * saturate((1.0 - U.y) * 6.0);
return float4((s.r * float3(3.0, 3.2, 3.6) + max(0.0, s.g - 0.08) * pow(saturate(sin(U.x * 3.14159)), 1.5) * float3(0.22, 0.38, 0.9)) * max(FL(Phase), Always) * end, 1.0);""",
                (("Part", 0), ("Phase", 0), ("Always", 0)), "return float3(0.0, 0.0, (FL(Phase) + Always > 0.0 ? 0.0 : -300000.0));")

LEVEL = "/Game/Maps/L_SkyArena"
L = unreal.EditorLevelLibrary
place = lambda x, y, z=0.0: unreal.Vector((x - 128) * 100.0, (y - 128) * 100.0, z)
if E.does_asset_exist(LEVEL):
    L.load_level(LEVEL)
    for a in L.get_all_level_actors():
        a.destroy_actor()
else:
    L.new_level(LEVEL)


def mesh_actor(asset, loc, label, scale=(1, 1, 1), mat=None, collide=False, turn=None, reach=1.0):
    a = L.spawn_actor_from_class(unreal.StaticMeshActor, loc, turn or unreal.Rotator(0, 0, 0))
    a.set_actor_label(label)
    c = a.static_mesh_component
    c.set_static_mesh(unreal.load_asset(asset))
    if mat:
        c.set_material(0, mat)
    c.set_cast_shadow(False)
    c.set_editor_property("can_ever_affect_navigation", False)
    c.set_editor_property("bounds_scale", reach)
    if not collide:
        c.set_collision_profile_name("NoCollision")
    a.set_actor_scale3d(unreal.Vector(*scale))
    return a


for path in sorted(E.list_assets(DEST)):
    name = path.rsplit(".", 1)[1]
    if name.startswith("SM_SA_") and not os.path.exists(DIR + "\\level\\" + name + ".fbx"):          # a piece of an earlier arena
        E.delete_asset(f"{DEST}/{name}")
    elif name.startswith("SM_SA_"):
        mesh_actor(f"{DEST}/{name}", unreal.Vector(0, 0, 0), name[3:])
slab = mesh_actor("/Engine/BasicShapes/Cube.Cube", unreal.Vector(-50, -50, -50), "SA_Floor", (260, 260, 1), collide=True)
slab.static_mesh_component.set_editor_property("visible", False)
PLANE = "/Engine/BasicShapes/Plane.Plane"
mesh_actor(PLANE, unreal.Vector(0, 0, -4200), "SA_CloudSea", (900, 900, 1), sea)
# clouds that pass: most of them below the islands, three thin ones over the heads
for i, (y, z, w, dense, speed) in enumerate(((60, -1100, 46, .85, 330), (84, -1900, 60, .9, 240), (112, -900, 40, .8, 380), (138, -1500, 56, .9, 270), (160, -800, 38, .8, 350),
                                             (188, -1700, 60, .9, 250), (214, -1000, 44, .85, 310), (100, 420, 34, .20, 420), (150, 460, 38, .20, 460), (186, 430, 32, .20, 390))):
    mat = instance(drift, f"MI_SA_Cloud{i}", Phase=(i * .381) % 1, Dense=dense, Speed=speed)
    mesh_actor(PLANE, place(128, y, z), f"SA_Cloud{i}", (w, w * .8, 1), mat, turn=unreal.Rotator(0, 0, 40 * (i % 3) - 40), reach=14.0)
for i, (x, y) in enumerate(((150, 162), (178, 146), (198, 126), (130, 188), (92, 208), (56, 132), (108, 98), (202, 78))):
    mat = instance(bolt, f"MI_SA_Bolt{i}", Part=i % 4, Phase=(i * 3) % 4)
    mesh_actor(PLANE, place(x, y, -1300), f"SA_Bolt{i}", (13, 52, 1), mat, turn=unreal.Rotator(90, 0, 135), reach=1.0)
sun = L.spawn_actor_from_class(unreal.DirectionalLight, unreal.Vector(0, 0, 1000), unreal.Rotator(0, -58, 20))
sun.set_actor_label("Sun")
c = sun.get_editor_property("light_component")
c.set_editor_property("mobility", unreal.ComponentMobility.MOVABLE)
c.set_editor_property("intensity", 0.7)
c.set_editor_property("light_color", unreal.Color(r=214, g=226, b=255))
sky = L.spawn_actor_from_class(unreal.SkyLight, unreal.Vector(0, 0, 500))
sky.set_actor_label("SkyLight")
c = sky.get_editor_property("light_component")
c.set_editor_property("mobility", unreal.ComponentMobility.MOVABLE)
c.set_editor_property("real_time_capture", False)
c.set_editor_property("source_type", unreal.SkyLightSourceType.SLS_SPECIFIED_CUBEMAP)
c.set_editor_property("cubemap", unreal.load_asset("/Engine/EngineResources/GrayTextureCube"))
c.set_editor_property("intensity", 0.4)
start = L.spawn_actor_from_class(unreal.PlayerStart, place(100, 156, 120))
start.set_actor_label("PlayerStart")
result = (pieces, len(L.get_all_level_actors()), L.save_current_level())
