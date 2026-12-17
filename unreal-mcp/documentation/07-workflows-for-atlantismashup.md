# 7. Suggested workflows for Atlantis MashUp **(inferred)**

Everything on this page is my advice, built on the features in files 01 to 05 and on the project's `CLAUDE.md`. Epic does not say any of it.

## What you already have

- Unreal MCP working at `http://127.0.0.1:8000/mcp` with the raw helper in `unreal-mcp/mcp_client.py`.
- Rules: read-only by default, check `GetCurrentLevel` before writing, save after each change.

## Quick wins

1. **Let Claude Code connect directly.** Click Generate Client Config (or run `ModelContextProtocol.GenerateClientConfig ClaudeCode`). It writes `.mcp.json` in `unreal/AtlantisMashUp/`. Then Claude Code sees the four meta-tools natively, with no curl or helper script. Keep `mcp_client.py` for scripted jobs.
2. **Turn on Auto Start Server** (likely on already in 5.9) so you no longer type `StartServer`.
3. **Put project rules in the editor as a skill.** A `Skills/` folder in the Unreal project with a `SKILL.md` for character import rules, folder layout and "save after each change". Every agent then reads the same rules through `AgentSkillToolset.GetSkills`.

## Workflows by task

| Task | Feature | How |
|---|---|---|
| Import a new character | MCP import tool or `execute_python` | Import Skeletal Mesh with your settings into `/Game/Characters/<Name>/`; `bSave` must be set explicitly. Then assign materials with one script. |
| Check characters | `execute_python` | Run the logic of `check_imported_characters.py` live and return a summary as the last expression. No headless run, no file lock. |
| Balance changes | `execute_python` + Data Table import | Edit or import DataTables, then export to `balance-manager/data/balance/`. |
| Build a town or reef layout | PCG with LLMs | Start from an example graph, ask for a plan, scatter in steps, check with Data View. |
| Blueprint and UI work | Blueprint and Widget Blueprint toolsets | Ask for a plan, review each call in Required Actions (panel) or the permission prompt (terminal). |
| Performance on mobile | Perf toolset (CSV, GPU profiler, Stats) | Agent captures stats in the editor and summarises. Real numbers still come from the phone. |
| Automated tests | Automation test tools | Agent runs tests and reads failures. Python toolset tests show in Session Frontend. |
| Concept art | Unreal Canvas | Only on a 5.9 Preview copy of the project, with your own provider keys. |

## Where you are limited

- **Mobile builds:** agents only help in the editor. No MCP on the Android phone in practice, and cooked builds only get runtime tools.
- **Builds and packaging:** your `CLAUDE.md` says the MCP plugin is reported to break cook. Epic's pages do not mention this. Keep cooking with the editor closed.
- **C++ tools:** adding one needs an editor restart.
- **Speed:** one call at a time on the game thread; batch through Python.
- **Experimental:** setting names and APIs may change in the next engine release, so recheck this folder after upgrading.
