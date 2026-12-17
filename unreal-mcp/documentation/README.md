# Unreal AI features for agents: index

What AI agents (Claude Code, Codex, Cursor and others) can do inside the Unreal Editor, and where they are limited. Written for Atlantis MashUp (Unreal Engine 5.9.0, Windows, Android target).

Source: Epic's [AI Features, Tools, and Plugins](https://dev.epicgames.com/documentation/unreal-engine/ai-features-tools-and-plugins-in-unreal-engine) page (UE 5.9 docs) and every page it links to. Read on 17 December 2026.

Anything marked **(inferred)** is my reading or advice. Epic's pages do not say it.

## The files

| File | What it covers |
|---|---|
| [01-unreal-mcp.md](01-unreal-mcp.md) | The MCP server inside the editor. Everything else builds on it. |
| [02-assistant-panel-external-agents.md](02-assistant-panel-external-agents.md) | Running Claude Code, Codex and others inside the editor's Unreal Assistant panel |
| [03-python-with-agents.md](03-python-with-agents.md) | Agents running editor Python, and writing your own toolsets and skills |
| [04-pcg-with-llms.md](04-pcg-with-llms.md) | Agents building Procedural Content Generation (PCG) graphs |
| [05-unreal-canvas.md](05-unreal-canvas.md) | Unreal Canvas: generating images, video, meshes and splats from your scene |
| [06-limits-and-security.md](06-limits-and-security.md) | Every limit in one place: status, platform, versions, security |
| [07-workflows-for-atlantismashup.md](07-workflows-for-atlantismashup.md) | **(inferred)** Which features fit this project, and suggested workflows |
| [sources.md](sources.md) | Every page read, with links |

## At a glance

| Feature | What it gives an agent | Status | Needs | Fit for this project **(inferred)** |
|---|---|---|---|---|
| Unreal MCP | Tools to read and change actors, Blueprints, materials, widgets, Niagara, Sequencer, PCG, profiling, tests | Experimental | Unreal MCP + All Toolsets plugins (on by default in 5.9) | High. You already use it. |
| Unreal Assistant panel with external agent | Your own Claude Code / Codex chat docked in the editor, wired to MCP | Not labelled experimental | Unreal Assistant + Unreal MCP plugins, Node.js, ACP adapter | Medium. Handy, but the terminal works too. |
| Python with agents | `execute_python` for bulk edits; custom toolsets and skills in Python | Not labelled (rides on experimental MCP) | Python Editor Script Plugin | High. Bulk imports, data tables, checks. |
| PCG with LLMs | Agent-built PCG graphs using Epic's PCG skills | Experimental | PCG Toolset, EditorToolset, optional Semantic Search | Medium. Good for scattering props in town and reef maps. |
| Unreal Canvas | Generate images, video, meshes, splats from scene renders; bring results back | Experimental, 5.9 Preview | NVIDIA GPU 8 GB+, own provider API keys, Unreal Canvas Bridge | Low to medium. Concept art and look exploration, not shipping assets. |

## Five things to know first

1. **Everything goes through Unreal MCP.** It is a local HTTP server at `http://127.0.0.1:8000/mcp` inside the editor. It is Experimental.
2. **No authentication.** Any program on your PC, or a browser page from localhost, can call editor tools. Keep it on loopback.
3. **Editor only for most tools.** Cooked and Shipping builds only expose tools marked `AIRuntimeCallable`. Commandlets (headless `UnrealEditor-Cmd`) do not auto-start the server.
4. **One call at a time.** Tools run on the game thread, one after another. Long calls can time out (Claude Code waits about 120 seconds).
5. **For bulk work, one Python script beats many tool calls.** Epic says so directly.
