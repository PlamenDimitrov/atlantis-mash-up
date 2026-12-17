# 3. Python with AI agents

**Status:** the page does not label it experimental, but it runs on Unreal MCP, which is. The GeometryToolset example lives under `Engine/Plugins/Experimental/`.
**Plugins:** Unreal MCP (with an agent connected) and **Python Editor Script Plugin**. Uses Toolset Registry and EditorToolset.
**Version:** UE 5.9.

Python helps agents in two ways: agents **run** editor Python, and you **extend** agents with Python toolsets and skills.

## A. Agents running Python

The `PythonScriptingTools` toolset in `EditorToolset` gives:

| Tool | Use |
|---|---|
| `execute_python` | Run editor Python (Execute access mode) |
| `search_symbols`, `get_symbol`, `grep_stubs` | Look up the Unreal Python API |
| `read_me` | Background notes, meant to be read once per conversation |

Rules for `execute_python`:

- All imports at the top. No `from x import *`. Breaking either rule rejects the script before it runs, with the line number.
- The **last expression is returned** as the result (like an interactive prompt). If it is an `await`, the awaited value is returned.
- `print` goes to the Output Log (`LogPython`), **not** to the result.
- A script can call other MCP tools with `await call_tool(name, **arguments)` using the full tool name. Results are checked against the tool's schema; reading a missing field raises `KeyError` that lists the real fields.

Epic's advice: for bulk edits (a widget tree, dozens of Material Instances) have the agent **write one script**. Use single tool calls for inspection, screenshots and compile errors.

### How an agent would use it **(inferred)**

- Batch-assign materials to all character skeletal meshes after import.
- Read every DataTable and return a JSON summary as the last expression, instead of printing.
- Check LOD counts and material slot counts across `/Game/Characters` live in the editor, without the headless `UnrealEditor-Cmd` run (which cannot save while the editor holds files).

## B. Writing your own toolsets in Python

A toolset is a class grouping related tools. It registers with the **Toolset Registry**, and every editor AI feature that reads the registry (including Unreal MCP) offers its tools. Write once, works everywhere.

Steps:

1. Put a module in a plugin's `Content/Python` folder.
2. Define the class there.
3. Register it from the plugin's `init_unreal.py`.

Conventions:

- Class: `@unreal.uclass()`, derived from `unreal.ToolsetDefinition`. Its docstring is the toolset description, so write it as "when to use this".
- Each tool: `@toolset_registry.tool_call(mode=...)` and `@staticmethod`. Methods without the decorator are not exposed.
- Modes: `unreal.ToolAccessMode.READ`, `WRITE`, `EXECUTE`.
- Type hints become the JSON schema: `list[T]`, `dict[str, V]`, `set[T]`, and `T | None` for optional.
- Google-style docstrings with `Args:` and `Returns:` describe parameters.
- Raise exceptions for errors (they reach the client as tool errors). Do not return error strings.
- Tools can be `async def` for long work.
- Tests go in `<package>/tests/`, registered with `register_test_runner('<package>.tests', '<Automation.Path>')`. They then show in Session Frontend automation tests.

Example from Epic: `Engine/Plugins/Experimental/Toolsets/GeometryToolset/Content/Python/geometry_toolset/geometry_ops.py` (class `GeometryTools`). Its `__init__.py` builds `Registration([geometry_ops.GeometryTools])` and `init_unreal.py` calls `.register()`.

After changing a Python toolset: reload the module, run `ModelContextProtocol.RefreshTools`, and reconnect the client if needed.

## C. Writing agent skills in Python

A skill is a named set of instructions an agent loads only when needed, so workflow knowledge stays out of tool descriptions.

- Class derived from `unreal.AgentSkill`, decorated with `@agent_skill` from `toolset_registry.agent_skill`.
- Docstring says when to apply it; the `instructions` attribute holds the text.
- Found automatically. No registration.
- Example: `PlacingActorsSkill` in `EditorToolset/Content/Python/editor_toolset/skills/placing_actors.py` (snapping actors to the ground).

Skills can also be C++ or Markdown (`SKILL.md`), see [01](01-unreal-mcp.md).

## Ideas for this project **(inferred)**

- An `AtlantisToolset` with READ tools like `check_character(name)` and `export_balance()`, wrapping the scripts in `game/unreal_export/`, so any agent can run them in the live editor.
- A skill that holds the character import rules from `CLAUDE.md` (skeletal mesh yes, materials/textures/animations no, `/Game/Characters/<Name>/`).

## Limits

- Top-level imports only, no star imports.
- `print` is not in the result.
- Toolset changes need reload + `RefreshTools` + maybe reconnect.
- `execute_python` is Execute mode, the broadest access. **(inferred)** Any script can do anything the editor can, including deleting assets, so review scripts before approving them.
