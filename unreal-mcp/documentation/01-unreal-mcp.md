# 1. Unreal MCP

**Status:** Experimental. Epic warns that APIs and data formats may change.
**Plugin:** `ModelContextProtocol`, shown as "Unreal MCP". Enabled by default in 5.9.
**Version:** documented for UE 5.9 (an earlier 5.8 page exists).
**Platform:** runs inside the editor process. Config examples cover Windows and Unix shells.

## What it does

Unreal MCP puts a Model Context Protocol server inside the Unreal Editor. Any MCP client (Claude Code, Codex, Cursor, Gemini CLI, VS Code with Copilot, MCP Inspector) connects over local HTTP and calls editor functions as tools.

Built-in tool areas: actors, Blueprints, Widget Blueprints, materials, MetaSounds, PCG, Niagara, Sequencer, Slate (UI) inspection, profiling, and automation tests. You can add your own tools (see [03-python-with-agents.md](03-python-with-agents.md)).

MCP features supported: **Tools** and **Resources**. **Prompts are not supported**, and no engine toolset provides Resources yet.

## Plugins

| Plugin | Default | Role |
|---|---|---|
| Unreal MCP (`ModelContextProtocol`) | On | The server |
| All Toolsets | On | Loads every default toolset. You can enable single toolset plugins instead. |
| Toolset Registry | Auto | Dependency. Where toolsets register. |
| Terminal | Optional | A terminal inside the editor |
| GASToolsets | Off, experimental | Gameplay Ability System tools (for example `GASToolsets.AttributeSetToolset`) |

Epic also mentions an `unreal-mcp` **Claude Code plugin** that provides a `create-toolset` skill.

## Setup

1. Edit > Plugins: check "Unreal MCP" and "All Toolsets" are on. Restart if asked.
2. Edit > Editor Preferences > Agentic Workflows > Model Context Protocol: **Auto Start Server** is on by default.
3. Connect an agent, either:
   - **Terminal:** click **Generate Client Config**. It writes `.mcp.json` to the project root (launcher build) or engine root (source build). Start the agent from that folder.
   - **Unreal Assistant panel:** no config file. See [02](02-assistant-panel-external-agents.md).
4. Optional: write server instructions (Editor Preferences, or Project Settings > Agentic Workflows > Model Context Protocol > Instructions, saved in `DefaultGame.ini`).
5. Test with a harmless prompt like "What actors do I have selected?"

Endpoint: `http://127.0.0.1:8000/mcp`. Transports: Streamable HTTP and SSE only. No stdio, no WebSocket.

**(inferred)** The project's `CLAUDE.md` says to run `ModelContextProtocol.StartServer` by hand. In 5.9 the server should auto-start. If it does not, check that Auto Start Server is on. Also, the PCG page (written against 5.8) says the plugin is off and the server does not auto-start, which is the older behaviour.

## How an agent uses it

Tool search is on by default, so `tools/list` returns only four meta-tools:

| Meta-tool | Use |
|---|---|
| `list_toolsets` | Names and descriptions of all toolsets |
| `describe_toolsets` | Tools in given toolsets |
| `describe_tools` | Input schema of given tools |
| `call_tool` | Run a tool |

Tool names are `<Toolset>.<Tool>`. C++ toolsets are `<Plugin>.<Class>` without the `U` prefix (for example `EditorToolset.ObjectToolset`). Python toolsets use their module path.

Notable toolsets named by Epic: `EditorToolset.EditorAppToolset`, `EditorToolset.ObjectToolset`, `EditorToolset.MaterialInstanceToolset`, `GASToolsets`, `AgentSkillToolset.GetSkills`. Editor subsystems also act as toolsets: `LevelSequenceEditorSubsystem`, `PCGEditorSubsystem`, `WidgetBlueprintEditorSubsystem`.

Runtime-callable toolsets (work in cooked builds too): NavMesh, Scene Capture, Console, Widget Finder, Perf (CSV, GPU profiler, Stats), Input.

Import tools for Sound Wave, Texture, Static Mesh, Skeletal Mesh, Data Table, Curve Table, String Table. `bReplaceExisting` and `bSave` default to **false**, so an agent must ask for overwrite and save explicitly.

### Access modes

Each tool declares an access mode: **Read**, **Write** or **Execute** (default Execute). C++ uses `AIAccessMode`, Python uses `mode=unreal.ToolAccessMode.<Mode>`. Other specifiers: `AICallable` (exposed in editor), `AIRuntimeCallable` (also in cooked builds), `AIIgnore` (hidden).

**(inferred)** Access modes let a client allow read tools freely and prompt for write or execute tools. That matches the project rule "read-only by default".

### Skills

Skills are instructions an agent loads on demand. They can be Markdown `SKILL.md` files or Python `@agent_skill` classes. Search folders: `<Plugin>/Skills/`, `<Project>/Skills/`, `Engine/Extras/AgentTools/Skills/`. An agent lists them with `AgentSkillToolset.GetSkills`.

**(inferred)** A `Skills/` folder in the Unreal project is a good place for project rules (import settings, naming, save after each change), so any agent picks them up from the editor.

## Settings reference

Editor Preferences > Agentic Workflows > Model Context Protocol:

| Setting | Default |
|---|---|
| Auto Start Server | true |
| Server Port Number | 8000 |
| Server URL Path | /mcp |
| Enable Tool Search | true |
| Additional Allowed Origins | empty |
| Dump Media To Disk | false (writes to `Saved/ModelContextProtocol/`) |
| Instructions | empty |
| Client Selection | Claude Code |

Console commands:

- `ModelContextProtocol.StartServer [port]`
- `ModelContextProtocol.StopServer`
- `ModelContextProtocol.RefreshTools`
- `ModelContextProtocol.GenerateClientConfig <ClaudeCode|Cursor|VSCode|Gemini|Codex|All>`

Command line: `-ModelContextProtocolStartServer`, `-ModelContextProtocolPort=N`.

Console variables: `ModelContextProtocol.WrapPODToolResultsInObject` (true), `ModelContextProtocol.AudioResultOggFormat` (false), `ModelContextProtocol.ProgressIntervalSeconds` (1.0), `ModelContextProtocol.PaginationPageSize` (0), `ModelContextProtocol.EnableAnalytics` (true).

Client config files: `.mcp.json` (Claude Code, Cursor, VS Code, Gemini; regenerating merges) and `.codex/config.toml` (Codex; written once, edit `[mcp_servers.unreal-mcp]` by hand afterwards).

Several editors at once: give each its own port and its own entry name in the client config.

## Debugging

- Output Log shows the bind address, port and path, and any startup error.
- Log categories: `LogModelContextProtocol` (set to Verbose for detail), `LogToolsetRegistry`.
- `initialize` returns instance info in `_meta["com.epicgames.unrealengine/instance"]`. Server name is `unreal-mcp`. **(inferred)** Use this to confirm which project an agent is talking to before writing anything.
- MCP Inspector: `npx @modelcontextprotocol/inspector`, connect by Streamable HTTP to `http://127.0.0.1:8000/mcp`.

## Limits

- Experimental.
- No authentication (see [06](06-limits-and-security.md)).
- Only Streamable HTTP and SSE.
- No Prompts; no engine Resources.
- Tool calls run one at a time on the game thread. Do not send overlapping calls.
- Long calls may time out (Claude Code around 120 s). Clients can send a `progressToken` for heartbeats or `notifications/cancelled` to cancel.
- Live Coding does not pick up new `UFUNCTION`s. A new C++ tool needs an editor restart.
- Restarting the editor (for example through `ExitEditor`) drops the client, which must reconnect.
- Commandlets do not auto-start the server. Cooked builds only offer `AIRuntimeCallable` tools.
