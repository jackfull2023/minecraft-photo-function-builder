# Building Spec Schema

Use this reference when converting a photo into structured input for `generate_mcfunction_datapack.py`.

## Minimal Spec

```json
{
  "name": "photo_building",
  "minecraft": {
    "pack_format": 48,
    "namespace": "build"
  },
  "origin": { "x": 0, "y": 64, "z": 0 },
  "size": { "width": 40, "depth": 24, "height": 28 },
  "palette": {
    "foundation": "minecraft:smooth_stone",
    "wall": "minecraft:stone_bricks",
    "wall_highlight": "minecraft:calcite",
    "wall_shadow": "minecraft:tuff",
    "glass": "minecraft:black_stained_glass_pane",
    "roof": "minecraft:deepslate_tiles",
    "trim": "minecraft:polished_andesite",
    "door": "minecraft:dark_oak_door[facing=south]"
  },
  "facade": {
    "floors": 3,
    "symmetry": true,
    "entrance": {
      "x_center_ratio": 0.5,
      "width_ratio": 0.16,
      "height_ratio": 0.24,
      "shape": "rectangle"
    },
    "window_rows": [
      { "count": 5, "y_ratio": 0.35, "height_ratio": 0.14, "width_ratio": 0.08, "shape": "rectangle" },
      { "count": 5, "y_ratio": 0.62, "height_ratio": 0.14, "width_ratio": 0.08, "shape": "rectangle" }
    ]
  },
  "roof": {
    "type": "gable",
    "height_ratio": 0.22,
    "overhang": 2
  },
  "details": {
    "columns": 0,
    "corner_pillars": true,
    "horizontal_bands": true
  },
  "notes": ["Single front photo; depth inferred."]
}
```

## Field Notes

- `minecraft.pack_format`: varies by Minecraft version. If unknown, choose the user's target version if provided, otherwise leave a note that it may need adjustment.
- `origin`: Minecraft world coordinate of the front-left-lower build anchor.
- `size.width`: X dimension.
- `size.depth`: Z dimension.
- `size.height`: total height including roof.
- `facade.entrance.*_ratio`: ratios against width/height.
- `window_rows[].y_ratio`: vertical center of the row as a ratio of total height.
- `roof.type`: one of `flat`, `gable`, `pyramid`, `dome_hint`. The generator supports simplified forms, not exact curved geometry.

## Interaction Pattern

When the user wants refinements, update only the relevant JSON fields:

- Too squat/tall: adjust `size.height`, `roof.height_ratio`, or row y ratios.
- Too plain: enable `corner_pillars`, `horizontal_bands`, increase `columns`.
- Windows wrong: adjust `window_rows[].count`, `width_ratio`, `height_ratio`.
- Door wrong: adjust `facade.entrance`.
- Colors wrong: adjust `palette`.
