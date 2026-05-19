# Minecraft Photo Function Builder

将真实建筑照片转换为可在 Minecraft Java Edition 中执行的 datapack（由分阶段的 `.mcfunction` 模块组成）。项目以照片为输入，推断一个紧凑的建筑 JSON 规范（building_spec.json），再根据该规范生成可复现的 Minecraft 命令模块。

## 功能
- 从一张或多张建筑照片提取简化的建筑规格（外立面优先）。
- 生成分阶段的 `.mcfunction` 模块，按执行顺序构建建筑：清理区域 → 地基 → 体量 → 挖空 → 立面 → 窗户 → 门厅 → 屋顶 → 细节。
- 输出可直接在世界中执行的命令（例如 `/function build:build_all`）。

## 快速开始
1. 将你的照片和 `building_spec.json` 放到工作目录。
2. 生成 datapack：

```bash
python scripts/generate_mcfunction_datapack.py --spec building_spec.json --out photo_build_datapack
```

3. 将生成的 datapack 放入 Minecraft 的 `saves/<world>/datapacks/`，在游戏内运行：

```text
/reload
/function build:build_all
```

## 规范与编辑
- 首先编辑 `building_spec.json` 来调整尺寸、层数、立面节奏、材料调色板和不确定性的注释（`notes`）。
- 脚本优先输出 `.mcfunction`，如果需要 `.schem`，建议在测试世界运行函数并使用 WorldEdit 导出。

## 输出示例
生成的 datapack 通常包含以下模块（按执行序）：

```
pack.mcmeta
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

## 设计原则
- 优先使用可读且可 diff 的 `.mcfunction` 文件。
- 在可能的位置使用 `fill` 命令处理矩形区域；稀疏细节使用 `setblock`。
- 坐标使用相对原点（X 左右，Y 高度，Z 深度），前立面位于 `origin.z`。

## 脚本位置
主生成脚本位于 `scripts/generate_mcfunction_datapack.py`，JSON 模式和示例见 `references/building_schema.md`。

---
已生成并推送到远程仓库；如需我为 README 添加更多使用示例、截图或徽章，请告知。
