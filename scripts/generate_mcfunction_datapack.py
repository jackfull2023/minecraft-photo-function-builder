#!/usr/bin/env python3
"""Generate a Minecraft Java datapack from a photo-derived building spec."""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
from typing import Any


DEFAULT_SPEC: dict[str, Any] = {
    "name": "photo_building",
    "minecraft": {"pack_format": 48, "namespace": "build"},
    "origin": {"x": 0, "y": 64, "z": 0},
    "size": {"width": 40, "depth": 24, "height": 28},
    "palette": {
        "foundation": "minecraft:smooth_stone",
        "wall": "minecraft:stone_bricks",
        "wall_highlight": "minecraft:calcite",
        "wall_shadow": "minecraft:tuff",
        "glass": "minecraft:black_stained_glass_pane",
        "roof": "minecraft:deepslate_tiles",
        "trim": "minecraft:polished_andesite",
        "door": "minecraft:dark_oak_door[facing=south]",
    },
    "facade": {
        "floors": 3,
        "symmetry": True,
        "entrance": {
            "x_center_ratio": 0.5,
            "width_ratio": 0.16,
            "height_ratio": 0.24,
            "shape": "rectangle",
        },
        "window_rows": [
            {
                "count": 5,
                "y_ratio": 0.35,
                "height_ratio": 0.14,
                "width_ratio": 0.08,
                "shape": "rectangle",
            },
            {
                "count": 5,
                "y_ratio": 0.62,
                "height_ratio": 0.14,
                "width_ratio": 0.08,
                "shape": "rectangle",
            },
        ],
    },
    "roof": {"type": "gable", "height_ratio": 0.22, "overhang": 2},
    "details": {"columns": 0, "corner_pillars": True, "horizontal_bands": True},
    "notes": [],
}


def deep_merge(base: dict[str, Any], override: dict[str, Any]) -> dict[str, Any]:
    result = dict(base)
    for key, value in override.items():
        if isinstance(value, dict) and isinstance(result.get(key), dict):
            result[key] = deep_merge(result[key], value)
        else:
            result[key] = value
    return result


def slug(value: str) -> str:
    normalized = re.sub(r"[^a-zA-Z0-9_/-]+", "_", value.strip().lower())
    normalized = normalized.strip("_")
    return normalized or "photo_building"


def clamp_int(value: int, minimum: int, maximum: int) -> int:
    return max(minimum, min(maximum, value))


def ratio_span(start: int, length: int, center_ratio: float, width_ratio: float) -> tuple[int, int]:
    center = start + round((length - 1) * center_ratio)
    width = max(1, round(length * width_ratio))
    x1 = center - width // 2
    x2 = x1 + width - 1
    return start + clamp_int(x1 - start, 1, length - 2), start + clamp_int(x2 - start, 1, length - 2)


def fill(x1: int, y1: int, z1: int, x2: int, y2: int, z2: int, block: str) -> str:
    lo_x, hi_x = sorted((x1, x2))
    lo_y, hi_y = sorted((y1, y2))
    lo_z, hi_z = sorted((z1, z2))
    return f"fill {lo_x} {lo_y} {lo_z} {hi_x} {hi_y} {hi_z} {block}"


def setblock(x: int, y: int, z: int, block: str) -> str:
    return f"setblock {x} {y} {z} {block}"


def write_function(root: Path, namespace: str, name: str, commands: list[str]) -> None:
    fn_dir = root / "data" / namespace / "function"
    fn_dir.mkdir(parents=True, exist_ok=True)
    (fn_dir / f"{name}.mcfunction").write_text("\n".join(commands) + "\n", encoding="utf-8")


def generate(spec: dict[str, Any], out_dir: Path) -> None:
    ns = slug(spec["minecraft"].get("namespace", "build")).replace("/", "_")
    pack_format = int(spec["minecraft"].get("pack_format", 48))
    origin = spec["origin"]
    size = spec["size"]
    palette = spec["palette"]
    facade = spec["facade"]
    roof_spec = spec["roof"]
    details = spec.get("details", {})

    x0 = int(origin["x"])
    y0 = int(origin["y"])
    z0 = int(origin["z"])
    width = max(8, int(size["width"]))
    depth = max(8, int(size["depth"]))
    height = max(8, int(size["height"]))
    roof_h = clamp_int(round(height * float(roof_spec.get("height_ratio", 0.2))), 2, max(2, height // 2))
    body_h = height - roof_h
    overhang = max(0, int(roof_spec.get("overhang", 1)))
    x1 = x0 + width - 1
    z1 = z0 + depth - 1

    out_dir.mkdir(parents=True, exist_ok=True)
    pack = {
        "pack": {
            "pack_format": pack_format,
            "description": f"Photo-derived Minecraft build: {spec.get('name', 'photo_building')}",
        }
    }
    (out_dir / "pack.mcmeta").write_text(json.dumps(pack, indent=2), encoding="utf-8")

    modules: list[str] = []

    clear_cmds = [fill(x0 - 2, y0, z0 - 2, x1 + 2, y0 + height + 4, z1 + 2, "minecraft:air")]
    write_function(out_dir, ns, "00_clear_area", clear_cmds)
    modules.append("00_clear_area")

    foundation_cmds = [
        fill(x0 - 1, y0, z0 - 1, x1 + 1, y0 + 1, z1 + 1, palette["foundation"]),
        fill(x0, y0 + 2, z0, x1, y0 + 2, z1, palette.get("trim", palette["foundation"])),
    ]
    write_function(out_dir, ns, "01_foundation", foundation_cmds)
    modules.append("01_foundation")

    mass_cmds = [
        fill(x0, y0 + 3, z0, x1, y0 + body_h, z1, palette["wall"]),
    ]
    write_function(out_dir, ns, "02_mass", mass_cmds)
    modules.append("02_mass")

    hollow_cmds = [
        fill(x0 + 2, y0 + 4, z0 + 2, x1 - 2, y0 + body_h - 1, z1 - 2, "minecraft:air"),
    ]
    write_function(out_dir, ns, "03_hollow", hollow_cmds)
    modules.append("03_hollow")

    facade_cmds = [
        fill(x0, y0 + 3, z0, x1, y0 + body_h, z0, palette["wall_highlight"]),
        fill(x0, y0 + 3, z1, x1, y0 + body_h, z1, palette["wall_shadow"]),
    ]
    if details.get("corner_pillars", True):
        pillar = palette.get("trim", palette["wall"])
        facade_cmds.extend(
            [
                fill(x0, y0 + 3, z0, x0 + 1, y0 + body_h, z0 + 1, pillar),
                fill(x1 - 1, y0 + 3, z0, x1, y0 + body_h, z0 + 1, pillar),
                fill(x0, y0 + 3, z1 - 1, x0 + 1, y0 + body_h, z1, pillar),
                fill(x1 - 1, y0 + 3, z1 - 1, x1, y0 + body_h, z1, pillar),
            ]
        )
    if details.get("horizontal_bands", True):
        floors = max(1, int(facade.get("floors", 2)))
        for idx in range(1, floors):
            by = y0 + 3 + round((body_h - 3) * idx / floors)
            facade_cmds.append(fill(x0, by, z0 - 1, x1, by, z0, palette.get("trim", palette["wall"])))
    write_function(out_dir, ns, "04_facade", facade_cmds)
    modules.append("04_facade")

    window_cmds: list[str] = []
    for row in facade.get("window_rows", []):
        count = max(0, int(row.get("count", 0)))
        if count == 0:
            continue
        wy_center = y0 + 3 + round((body_h - 4) * float(row.get("y_ratio", 0.5)))
        wh = max(2, round(height * float(row.get("height_ratio", 0.12))))
        ww = max(1, round(width * float(row.get("width_ratio", 0.08))))
        usable_left = x0 + 4
        usable_right = x1 - 4
        span = max(1, usable_right - usable_left)
        for idx in range(count):
            ratio = (idx + 1) / (count + 1)
            cx = usable_left + round(span * ratio)
            wx1 = clamp_int(cx - ww // 2, x0 + 2, x1 - 2)
            wx2 = clamp_int(wx1 + ww - 1, x0 + 2, x1 - 2)
            wy1 = clamp_int(wy_center - wh // 2, y0 + 5, y0 + body_h - 2)
            wy2 = clamp_int(wy1 + wh - 1, y0 + 5, y0 + body_h - 2)
            window_cmds.append(fill(wx1, wy1, z0, wx2, wy2, z0, palette["glass"]))
            window_cmds.append(fill(wx1, wy1, z1, wx2, wy2, z1, palette["glass"]))
    write_function(out_dir, ns, "05_windows", window_cmds)
    modules.append("05_windows")

    entrance = facade.get("entrance", {})
    ex1, ex2 = ratio_span(x0, width, float(entrance.get("x_center_ratio", 0.5)), float(entrance.get("width_ratio", 0.16)))
    eh = clamp_int(round(height * float(entrance.get("height_ratio", 0.22))), 3, body_h - 2)
    entrance_cmds = [
        fill(ex1, y0 + 3, z0, ex2, y0 + 2 + eh, z0, "minecraft:air"),
    ]
    door_block = palette.get("door")
    if door_block and ex2 - ex1 <= 3:
        for dx in range(ex1, ex2 + 1):
            entrance_cmds.append(setblock(dx, y0 + 3, z0, door_block))
    else:
        entrance_cmds.append(fill(ex1, y0 + 3, z0, ex2, y0 + 3, z0, palette.get("trim", palette["wall"])))
    if entrance.get("shape") == "arch":
        entrance_cmds.append(fill(ex1 + 1, y0 + 2 + eh, z0, ex2 - 1, y0 + 2 + eh, z0, palette.get("trim", palette["wall"])))
    write_function(out_dir, ns, "06_entrance", entrance_cmds)
    modules.append("06_entrance")

    roof_cmds: list[str] = []
    roof_type = roof_spec.get("type", "gable")
    roof_block = palette["roof"]
    if roof_type == "flat":
        roof_cmds.append(fill(x0 - overhang, y0 + body_h + 1, z0 - overhang, x1 + overhang, y0 + body_h + 2, z1 + overhang, roof_block))
    elif roof_type == "pyramid":
        for layer in range(roof_h):
            roof_cmds.append(
                fill(
                    x0 - overhang + layer,
                    y0 + body_h + 1 + layer,
                    z0 - overhang + layer,
                    x1 + overhang - layer,
                    y0 + body_h + 1 + layer,
                    z1 + overhang - layer,
                    roof_block,
                )
            )
    else:
        for layer in range(roof_h):
            roof_cmds.append(
                fill(
                    x0 - overhang + layer,
                    y0 + body_h + 1 + layer,
                    z0 - overhang,
                    x1 + overhang - layer,
                    y0 + body_h + 1 + layer,
                    z1 + overhang,
                    roof_block,
                )
            )
    write_function(out_dir, ns, "07_roof", roof_cmds)
    modules.append("07_roof")

    detail_cmds: list[str] = []
    columns = max(0, int(details.get("columns", 0)))
    if columns:
        usable_left = x0 + 3
        usable_right = x1 - 3
        span = max(1, usable_right - usable_left)
        for idx in range(columns):
            cx = usable_left + round(span * (idx + 1) / (columns + 1))
            detail_cmds.append(fill(cx, y0 + 3, z0 - 1, cx, y0 + body_h, z0 - 1, palette.get("trim", palette["wall"])))
    write_function(out_dir, ns, "08_details", detail_cmds)
    modules.append("08_details")

    build_all = [f"function {ns}:{name}" for name in modules]
    write_function(out_dir, ns, "build_all", build_all)

    summary = {
        "name": spec.get("name", "photo_building"),
        "namespace": ns,
        "origin": origin,
        "size": size,
        "modules": modules + ["build_all"],
        "run": ["/reload", f"/function {ns}:build_all"],
    }
    (out_dir / "generation_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--spec", required=True, type=Path, help="Path to building spec JSON.")
    parser.add_argument("--out", required=True, type=Path, help="Output datapack directory.")
    args = parser.parse_args()

    raw = json.loads(args.spec.read_text(encoding="utf-8-sig"))
    spec = deep_merge(DEFAULT_SPEC, raw)
    generate(spec, args.out)


if __name__ == "__main__":
    main()
