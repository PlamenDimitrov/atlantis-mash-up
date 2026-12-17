# 4. PCG with LLMs through Unreal MCP

**Status:** Experimental.
**Plugins:** Unreal MCP, **PCG Toolset**, **EditorToolset** (so the agent sees your selection). Optional: **Semantic Search** and **Semantic Search Toolset**, **PCG Biome Core** (for biome skills), **PCG Primitives** (built-in example graphs).
**Version:** page is in the 5.9 docs but links to the 5.8 MCP page. Semantic Search ships with 5.8 and later.

## What it does

Lets an agent create and edit Procedural Content Generation (PCG) graphs: scattering, roads, city blocks, facades, biomes. Epic ships **skills** that teach the agent how, plus a **Data View** tool that shows what a node produced.

## Setup

1. Make sure the MCP server is running (see [01](01-unreal-mcp.md)).
2. Enable PCG Toolset. The server picks it up without restart.
3. Ask the agent to list skills and read **Skill_PCGGraphGeneration**. Epic calls this required at the start of a session.
4. Optional: limit which skills show with Agent Skill Allowed Names / Blocked Names (Editor Preferences > Plugins > Toolset Registry).
5. Optional: add your own example graph folders in Project Settings > Plugins > PCG Toolset > Example Graph Directories.
6. Optional Semantic Search: enable both plugins, add an OpenAI-compatible embedding API key (Editor Preferences > Plugins > Semantic Search), then index assets with the **AI** toggle in the Content Browser. Indexes Blueprints, Static and Skeletal Meshes, Textures, Materials, Material Instances.

## Skills

| Skill | For |
|---|---|
| Skill_PCGGraphGeneration | Main one: rule-based or spatial generation (vegetation, city blocks, roads) |
| Skill_PCGShapeGrammarDefinition | Module sequences along paths (facades, corridors, street furniture) |
| Skill_PCGMeshPartition | PCG on Mesh Terrain, layer order, material weights |
| Skill_PCGInstancingOnMeshActor | Scatter detail on a mesh surface (Poisson). Warns against millions of points on big meshes. |
| Skill_PCGBiomeCore | Build a biome system from scratch |
| Skill_PCGBiomeCoreRefinement | Fix biomes that spawn nothing or only partly |
| Skill_PCGAssetZoo | Lay assets out in a grid with frames |
| Skill_InstantLevelOperations | One-off batch edits (scatter, align a selection) with an instant graph |

## Epic's recommended workflow

1. Load MCP, enable PCG Toolset.
2. Have the agent read the graph generation skill.
3. Find a similar example graph; prefer copying an existing graph to building from scratch (less ambiguity, less context used).
4. Select the assets or actors yourself.
5. Have the agent review references, then **give a plan** before changing anything.
6. Run in small steps, and watch and correct.

Useful prompts Epic gives: "List the nodes you intend to modify", "What examples or references are you planning to use?", "Use Data View to analyze the generated attributes."

## How an agent would use it here **(inferred)**

- Scatter rocks, coral and debris in the reef map, or crates and palms in the desert town, using Skill_InstantLevelOperations for quick one-off passes.
- Mobile target: ask the agent to keep instance counts low and use HISM/ISM, and test on the slow phone. Epic's docs say nothing about mobile.

## Limits

- Experimental.
- Data View: the first call only turns inspection on; run the graph again before data appears. No support for nodes that run more than once (inside loops).
- Most PCG tools return everything, so keep requests narrow (one graph, given attributes, point ranges). Big graphs and big datasets cost a lot of time and context.
- The agent will not reach for Data View unless you mention it, and may skip examples and build from scratch unless reminded.
- Semantic Search needs a paid embedding API key **(inferred: the provider bills it)** and an indexing pass first.
