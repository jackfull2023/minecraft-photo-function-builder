---
name: minecraft-photo-function-builder
description: Convert one or more real building photos into Minecraft Java Edition datapacks containing executable .mcfunction building modules. Use when the user provides or references building images and wants Codex to infer a simplified block architecture, create/edit a structured building JSON spec, generate Minecraft function files, or iteratively refine a photo-based Minecraft build without doing GUI/game validation yet.
---

# Minecraft Photo Function Builder

## Purpose

Turn building photos into a Minecraft Java datapack made of staged `.mcfunction` modules. Treat the photo as non-structured source data, extract a compact building JSON spec, then use the bundled generator to emit deterministic commands.

Do not claim exact 3D reconstruction from a single photo. Make a practical facade-first interpretation unless the user provides side/back/plan images.

## Workflow

1. Inspect the image(s) and extract a building spec JSON:
   - overall target size, origin, and Minecraft version
   - facade symmetry, floor count, roof type, entrance, windows, towers/columns, palette
   - output modules and execution order
2. Save the JSON as `building_spec.json` in the user's chosen output folder.
3. Run `scripts/generate_mcfunction_datapack.py`:
   ```bash
   python <skill>/scripts/generate_mcfunction_datapack.py --spec building_spec.json --out photo_build_datapack
   ```
4. Report generated files and the Minecraft commands:
   ```text
   /reload
   /function build:build_all
   ```
5. When the user wants changes, edit the JSON spec first, regenerate, and summarize exactly what changed.

For the JSON schema and examples, read `references/building_schema.md`.

## Design Rules

- Prefer `.mcfunction` first. It is readable, easy to diff, and easy to edit interactively. Suggest exporting to `.schem` later with WorldEdit after the in-game result looks acceptable.
- Keep modules staged: clear area, foundation, mass, hollow, facade, windows, entrance, roof, details.
- Generate `fill` commands for rectangular ranges; use `setblock` only for sparse details.
- Preserve execution order. Later commands overwrite earlier commands, like SQL DML.
- Use `minecraft:air` intentionally for doors/windows/interior hollowing.
- Keep coordinates relative to a clear origin:
  - X = left/right
  - Y = height
  - Z = depth
  - front facade at `origin.z`
- If the image is ambiguous, make conservative assumptions and write them in the spec under `notes`.

## Photo Interpretation Heuristics

- Single front photo: prioritize facade, roofline, entrance, visible window rhythm, and color palette. Infer depth from target width unless the user specifies it.
- Multi-view photos: combine front/side/back into one spec and mark which features came from which view in `notes`.
- Classical/stone buildings: use `stone_bricks`, `calcite`, `tuff`, `polished_andesite`, `black_stained_glass_pane`.
- Dark roofs: use `deepslate_tiles`, `deepslate_tile_stairs`, `deepslate_tile_slab`.
- Modern glass buildings: use `white_concrete`, `light_gray_concrete`, `tinted_glass`, `black_stained_glass_pane`.
- Brick buildings: use `bricks`, `brick_stairs`, `granite`, `dark_oak_trapdoor`.

## Output Contract

The generated datapack should include:

```text
pack.mcmeta
data/build/function/build_all.mcfunction
data/build/function/00_clear_area.mcfunction
data/build/function/01_foundation.mcfunction
data/build/function/02_mass.mcfunction
data/build/function/03_hollow.mcfunction
data/build/function/04_facade.mcfunction
data/build/function/05_windows.mcfunction
data/build/function/06_entrance.mcfunction
data/build/function/07_roof.mcfunction
data/build/function/08_details.mcfunction
```

If the user asks for a direct `.schem`, explain that this skill currently produces `.mcfunction`; recommend running the functions in a test world and saving the result with WorldEdit:

```text
//copy
//schem save <name>
```
