# Unreal MCP: commands that work in this project

Gameplay architecture (event-driven, no per-frame gameplay Tick): see [EVENT_DRIVEN.md](EVENT_DRIVEN.md).

These commands were tested against the open editor (Unreal 5.9, project `unreal/AtlantisMashUp`)
through the built-in MCP server at `http://127.0.0.1:8000/mcp`. The editor must be open with
`ModelContextProtocol.StartServer` run. Do not restart the editor for these changes.

Helper: [mcp_client.py](mcp_client.py) wraps the session setup, retries and error handling.

## 1. Session

Every request after `initialize` needs the `Mcp-Session-Id` header and `MCP-Protocol-Version: 2025-06-18`.

```python
import sys; sys.path.insert(0, "unreal-mcp")
from mcp_client import Editor
ed = Editor()          # initialize + notifications/initialized
```

Raw equivalent (PowerShell is not needed; use Git Bash):

```bash
INIT=$(curl -s -i -X POST http://127.0.0.1:8000/mcp -H "Content-Type: application/json" \
  -H "Accept: application/json, text/event-stream" -H "MCP-Protocol-Version: 2025-06-18" \
  -d '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2025-06-18","capabilities":{},"clientInfo":{"name":"x","version":"1"}}}' \
  | grep -i mcp-session-id | tr -d '\r' | awk '{print $2}')
```

Session ids expire. If calls start failing with a session error, initialize again.

## 2. Discovery (read-only)

| Call | Use |
|---|---|
| `list_toolsets` | every toolset name and a one-line description |
| `describe_toolsets` with `toolset_names: [...]` | tool names of a toolset |
| `describe_tools` with `tool_names: [...]` | input schema of a tool (**the argument is `tool_names`**) |

Always read the schema first. Wrong argument names return "unrecognized parameter(s)" and list the valid ones.

## 3. Level (`EditorToolset.LevelToolset`)

```python
ed.call("EditorToolset.LevelToolset", "GetCurrentLevel")      # "/Game/Maps/L_LandCity"
ed.call("EditorToolset.LevelToolset", "FindActors")           # every actor: label, class, actorPath, bounds
ed.call("EditorToolset.LevelToolset", "RemoveFromScene", actor={"refPath": ACTOR_PATH})
ed.call("EditorToolset.LevelToolset", "AddToSceneFromAsset",
        assetPath="/Game/Characters/RifleMale/rifle_male_LOD0", name="SK_RifleMale",
        xform={"translation": {"x": -300, "y": 0, "z": 0},
               "rotation": {"pitch": 0, "yaw": 0, "roll": 0},
               "scale3D": {"x": 0.9945, "y": 0.9945, "z": 0.9945}})
ed.call("EditorToolset.LevelToolset", "SaveCurrentLevel")     # saves the open level
```

Actor paths look like `/Game/Maps/L_LandCity.L_LandCity:PersistentLevel.SkeletalMeshActor_2`.
Get them from `FindActors`. Labels are not unique, so match `actorPath` when you need one actor.

Note: `ReplaceActorsWithAsset` returned success but did **not** replace the actor. Remove and add instead, as above.

## 4. Actors (`EditorToolset.ActorToolset`)

- `GetActorTransform(actor=...)`, `SetActorTransform`, `GetComponents(actor=...)`, `GetActorBounds`, `AddTag`, `LookAt`.
- There is no tool to set an animation on a component. Use the Python tool (section 7).

## 5. Skeletal meshes and assets

```python
# Import a mesh (FBX). Creates the mesh and skeleton. Set bSave true to write to disk.
ed.call("EditorToolset.SkeletalMeshToolset", "ImportFile",
        folderPath="/Game/Characters/RifleMale", assetName="rifle_male_LOD0",
        sourceFile=r"D:\Projects\atlantismashup\game\characters\rifle\rifle_male_LOD0.fbx",
        bImportMaterials=False, bImportTextures=False, bImportAnimations=False,
        bCreatePhysicsAsset=True, bReplaceExisting=True, bSave=True)

# Get bone names (argument is `mesh`, not skeletalMesh)
ed.call("EditorToolset.SkeletalMeshToolset", "GetBoneNames",
        mesh={"refPath": "/Game/Characters/RifleMale/rifle_male_LOD0.rifle_male_LOD0"})

ed.call("EditorToolset.AssetToolset", "Delete", path="/Game/Characters/RifleMale/rifle_male_run_src")
ed.call("EditorToolset.AssetToolset", "Move", path=OLD, newPath=NEW)
```

Animation clips (AnimSequence) cannot be imported on their own through `ImportFile`
("nothing to import" or "is a AnimSequence, not a SkeletalMesh"). The working route:

1. Export the mesh with the clip baked in (`build_rifle_male.py` writes `rifle_male_idle_mesh.fbx`, `rifle_male_run_mesh.fbx`).
2. Import that file with `ImportFile`, `bImportAnimations=True`, `skeleton={"refPath": ".../rifle_male_LOD0_Skeleton.rifle_male_LOD0_Skeleton"}`. This creates `<name>_Anim`.
3. Delete the extra mesh and rename the `_Anim` asset with `Move`.

Assets that are in use must be deleted only after you are sure nothing references them.

## 6. Blueprints (`BlueprintToolsets.BlueprintDslToolset`)

The graph DSL reads and writes Blueprint graphs as text.

```python
ed.call("BlueprintToolsets.BlueprintDslToolset", "Read",
        assetPath="/Game/TopDown/Blueprints/BP_TopDownCharacter", scope="EventGraph")
# returns {"dsl": "...", "revision": "..."}; an empty dsl means an empty graph
ed.call("BlueprintToolsets.BlueprintDslToolset", "Docs")      # full grammar and dialect rules
ed.call("BlueprintToolsets.BlueprintDslToolset", "Schema", ...)  # pins of one node type
```

- `Read` takes `assetPath` and `scope` (`EventGraph`, `UserConstructionScript`, or empty for the whole asset). Not `asset`.
- `Write` and `Edit` apply changes transactionally. `Edit` needs the latest revision.
- Asset paths in expressions are quoted strings: `"/Game/Characters/RifleMale/rifle_male_run"`.
- `BlueprintToolsets.BlueprintToolset` has `ListGraphs`, `GetClassSettings`, `FindNodes`, `GetNodeTypePins`, and more.

## 7. Python inside the editor (`PythonScriptingTools`)

This runs unsandboxed Python with the `unreal` module, in the open editor. Use it for work the other tools cannot do,
such as setting an animation mode on a component.

```python
ed.run_python(open("unreal-mcp/example_set_idle.py").read())
```

Rules that matter:

- The argument is `script`, and it is an object: `{"content": "<code>", "language": "Python"}`. A plain string is refused.
- `print` output goes to the editor log, not back to you. To read a value, make the last expression a string
  (the tool returns it as `returnValue`).
- Example: setting single-node idle on a placed skeletal actor:

```python
import unreal
sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
actor = [a for a in sub.get_all_level_actors() if a.get_actor_label() == "SK_RifleMale"][0]
comp = actor.get_component_by_class(unreal.SkeletalMeshComponent)
anim = unreal.load_asset("/Game/Characters/RifleMale/rifle_male_idle")
comp.set_editor_property("animation_mode", unreal.AnimationMode.ANIMATION_SINGLE_NODE)
comp.set_editor_property("animation_data",
    unreal.SingleAnimationPlayData(anim_to_play=anim, saved_looping=True, saved_playing=True))
"ok"
```

Look up API names with `search_symbols` or `get_symbol` through `PythonScriptingTools` before guessing.

## 8. Errors you will see, and what they mean

| Message | Meaning | Action |
|---|---|---|
| "Not run: the Unreal Editor is running a slow task" | editor busy | wait about 40 s and retry (the client does this) |
| "Not available while PIE is active" | Play In Editor is running | stop Play, then retry |
| "unrecognized parameter(s) [x]" | wrong argument name | check the schema with `describe_tools` |
| "is a AnimSequence, not a SkeletalMesh" | you pointed a mesh import at an animation asset | use the bake route in section 5 |
| "Expected non-empty array parameter" | list argument was passed as a string or missing | pass a list, e.g. `tool_names: [...]` |

## 9. Saving

- `SaveCurrentLevel` saves the open level. Verify with the file's modified time.
- Save Blueprints with the Blueprint tools (after a write) or `SaveAsset` in `AssetToolset`.
- Do not save headless (`UnrealEditor-Cmd.exe`) while the editor is open. Use MCP only.

## 10. Rules from CLAUDE.md that still apply

- Before any write, check `GetCurrentLevel`. Do not `LoadLevel` over unsaved work without asking.
- Read first, then change. Changes to content need the user's go-ahead unless the user has already asked for them.
- Never kill the editor process.
