# 5. Unreal Canvas

**Status:** Experimental.
**Version:** requires **UE 5.9 Preview**. Epic says Preview builds are not for production and suggests a copy of your project. **(inferred)** You run 5.9.0 (launcher build), so check Edit > Plugins for "Unreal Canvas Bridge" before planning on it.
**Hardware:** NVIDIA GPU with at least 8 GB VRAM for local steps. Depth Anything model is Windows x64 only.
**Plugins:** enable only **Unreal Canvas Bridge**; it pulls in Unreal Canvas Spatial Annotations, Unreal Canvas Graph, Unreal MCP, rendering, media and Python support.
**Cost:** bring your own provider API keys. Local steps are free; generation and agent use are billed by the provider.

## What it does

A shared board, in an editor tab, where you and AI agents make and refine images, video, 3D meshes, Gaussian splats, audio and text, starting from a prompt, reference media, or a render of your own scene. Results go back into the level.

Work surfaces:

- **Toolshelf:** pick a tool (Image, Video, Mesh, Splat, Audio, Text), give inputs, generate. Results appear as cards or decks.
- **Graph:** typed nodes in a graph, shown on the board as an Action card. Graphs can nest. Good for repeatable processes.
- **Agent:** describe the outcome; an agent plans and runs it with the available tools, asking for approval where set.
- **Toolbox:** built-in steps: Viewport Render, Viewport Snapshot, Sequence Render, Modify Viewport (Spatial).

## Data flow

Into Canvas: viewport renders and passes (Beauty, Depth, Normal, Edges), Level Sequence renders, live viewport stream, selected Content Browser assets, 3D annotations.

Back to the editor: cutout actors, imported meshes, images and splats, placing assets in the level, rigged files as skeletal meshes, object-reposition sequences.

## Providers and agents

- Model providers named: **fal.ai, Scenario** (key format `id:secret`), **Luma** (and Luma Agents), **World Labs**, plus local models.
- Optional local models (about 1.8 GB, downloaded only if you agree): SAM 2.1 Large / Base Plus (segmentation), Depth Anything 3 Base (depth). Both Apache-2.0.
- Agent options: **Claude Code** (CLI), **Codex** (CLI), or other providers by company sign-in or API. Set in the Agents panel: Check connection, pick model, Send test message (may be billed).
- Models carry badges: Approved, Limited Use, Unreviewed. Project policy can block models.

## Setup

1. Edit > Plugins > Unreal Canvas Bridge. Accept the experimental warning and restart (startup gets slower).
2. Tools > Unreal Canvas > Install Unreal Canvas. Say Yes to the local models if you want segmentation, depth and edges.
3. Settings: Model Providers (paste keys), Model Catalog (pick runnable models), Default Models (image, video, mesh, splat, upscale). Keys from environment variables or a keys file override keys in Settings.
4. Health check: panel loads; note versions (Help > About Unreal Canvas); no needed provider shows Missing; at least one image model runs; run Viewport Render (free, starts Play In Editor); optional first generation and agent test (billed).

## How an agent would use it **(inferred)**

- Concept passes: render the top-down camera view of a town, ask for "sunken Atlantis" variations, compare in a deck.
- Placeholder props: generate a mesh for a prop, import it, and replace it later with a Blender model.
- Generated meshes and rigs "may need cleanup" (Epic). For a mobile game with strict LOD and material rules, treat output as reference or placeholder, not final art.

## What it changes in your project

- The Canvas server starts with the editor.
- Quick Render uses PIE by default.
- Cutout actors save with the level; review them before cooking.
- Imports go to `/Game/Merlin` by default. **(inferred)** Move them to the project's own folders.
- Render output goes to `Saved/UnrealCanvasSequenceRender` and can get large.
- Canvases and uploads live under `%APPDATA%` and `%LOCALAPPDATA%` on Windows unless you change Storage.

## Limits

- Experimental, Preview build.
- NVIDIA GPU 8 GB+.
- Needs network for models, Python packages and providers.
- Keep the Canvas client open while work runs; closing it can interrupt scripts.
- Results vary by model; batch or re-run actions can trigger extra paid calls.
