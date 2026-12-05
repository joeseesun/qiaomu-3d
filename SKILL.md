---
name: qiaomu-3d
description: |
  用内置的 Forma 引擎（纯 Rust 无头 3D 建模，原生 + WASM，已打包，无需安装 Blender）把一句话描述变成水密 3D 模型：参数化建模、自动水密校验、4 视图 PNG 渲染、导出 GLB/STL/3MF/STEP/OBJ/SVG 图纸，并一键生成可拖动旋转的 3D 网页。
  触发：用户说 做个 3D 模型、建模、生成 3D、3D 打印零件、画个齿轮/外壳/支架/螺栓/杯子/纸飞机、导出 STL/GLB/3MF/STEP、渲染 3D 预览图、做一个 3D 网页/3D 展示页、headless Blender 替代、create a 3D model, CAD part, mesh, render 3D, export glb/stl。
  Excludes: 照片/文字到写实角色或有机雕刻的 AI 生成（如 Meshy、TRELLIS）、编辑已有 Blender 工程或动画绑定、受力/有限元分析、纯 2D 图片生成。
metadata:
  author: 向阳乔木
  copyright: Copyright (c) 向阳乔木
  x: https://x.com/vista8
  github: https://github.com/joeseesun/
  engine: Forma 0.4.5 (https://github.com/wrong-nebula/forma, GPL-3.0-or-later)
---

# Qiaomu 3D

把需求写成一段 `Forma-Pipe` 参数化脚本，用内置引擎在毫秒级构建出**水密**实体，先看图再交付：PNG 预览、GLB/STL/3MF/STEP 等文件，以及可选的单文件 3D 网页。

## 运行时（已内置，不要另装）

所有命令都通过包装脚本运行，`<skill>` 指本 skill 的绝对路径：

```bash
bash <skill>/scripts/forma3d.sh --which      # 看会用哪个运行时
bash <skill>/scripts/forma3d.sh spec         # ~485 token 语言速查，建模前读一次
```

选择顺序：`FORMA_BIN` → 内置原生二进制（macOS arm64、Linux x86_64/aarch64）→ Node 18+ 运行内置 WASM（Windows、Intel Mac 等）。`FORMA_RUNTIME=wasm|native` 可强制。都不可用时脚本会明确报错，提示安装 Node.js，不要改用 Blender 或别的方案。

## 任务路由

| 用户要的 | 做法 | 参考 |
|---|---|---|
| 造一个零件/物体 | 写 `.forma` 脚本 → `eval --strict --critique --scene` | [语言速查](references/forma-pipe.md) |
| 纸张、布、薄壳、折叠件 | `sheet([[...截面点...] for i in range(n)], t=)` | [建模手册·薄片](references/modeling-playbook.md#薄片与折纸) |
| 3D 打印 | 开头 `units("mm")`，导出 `.3mf`/`.stl` | [建模手册·打印](references/modeling-playbook.md#3d-打印) |
| 网页 / Three.js / 游戏引擎 | 导出 `.glb`（Y-up，PBR 材质） | — |
| 工程图 | `--draw part.svg`（带尺寸三视图） | — |
| 3D 展示网页 | `scripts/make_viewer.py`（GLB 内嵌，双击即开） | [网页查看器](references/web-viewer.md) |
| 多轮交互式迭代 | MCP：`forma3d.sh --mcp`（eval/inspect/tx/export 4 个工具） | [语言速查·MCP](references/forma-pipe.md#mcp) |
| 已有 STL/GLB 的体检 | `forma3d.sh inspect file.stl`（仅原生运行时） | — |

## 工作流

1. **定需求**：用途（渲染展示 / 3D 打印 / 网页）、单位（打印用 mm，网页默认 m）、关键尺寸。真实物件（接口、螺丝孔、设备外形）先查资料，确定真实尺寸，不要猜。
2. **写脚本**：在用户项目目录写 `<name>.forma`。参数放顶部当标量，重复结构用 `def` 宏和 `[... for i in range(n)]`，辅助刀具以 `_` 开头（不会进入导出）。一次写完整个零件或装配，不要每轮只加一个图元。
3. **构建 + 校验**：
   ```bash
   bash <skill>/scripts/forma3d.sh eval --strict --critique --scene --json \
     --out model.glb --render preview.png --size 1024 model.forma > obs.json
   ```
   - 退出码 `3` = 不水密/非流形，已自动回滚，修脚本再跑。不要用 `--no-strict` 绕过。
   - 每个零件都要满足 `WT=ok NM=0 B=0`；`size=[...]` 核对目标尺寸；装配用 `clearance(a, b)` 确认 `CLEAR`，或者确认是有意的接触。
   - `lint` 警告逐条判断：纸、布等薄片出现 `THIN_WALL` 属正常；`FLOATING_SHELL`、`PART_INTERSECTION` 通常是建模错误。
4. **必须看图**：再渲染 `--view iso` 单视图，用读图工具实际看 `preview.png`（quad 四视图）和 iso 图，检查比例、朝向、穿插、缺面。看不对就改脚本重跑。没看过图不交付。
5. **导出**：多零件一律加 `--scene`（否则只导出最后修改的零件）。按用途选格式：`.glb` / `.stl` / `.3mf` / `.step`（多面体 STEP，无 NURBS）/ `.obj` / `--draw .svg`。
6. **网页（按需）**：
   ```bash
   python3 <skill>/scripts/make_viewer.py model.glb -o index.html \
     --title "标题" --subtitle "一句话说明" --obs obs.json --unit mm --theme night --motion float
   ```
   生成后用无头浏览器截一张图看一下（方法见 [网页查看器](references/web-viewer.md)）。
7. **汇报**：给出文件路径、关键指标（零件数、尺寸、水密、耗时）、预览图，以及有意保留的 lint 警告和理由。

## 关键坑（实测）

- `mirror(y)` 是**并入**一份镜像副本，不是翻转；要得到对称的另一半，请用参数（如 `s=-1`）单独生成。
- `sheet()` 的截面在尖端不能缩到 0，加厚后会自相交（`self-intersecting surface`），要留最小宽度。
- 贯穿孔的刀具要比板高（0.4 厚的板用 1.0 高的圆柱）；两个实体 `add` 合并时要重叠约 0.02，不要只贴在同一个面上。
- 先 `bevel` 再 `shell`；多孔用一次 `cut(..., at=[...])` 批量切。
- `--json` 写 stdout，可读文本写 stderr，所以重定向 stdout 就能拿到干净的 JSON。

## 边界

- 只写用户指定目录的文件；不联网（网页查看器打开时从 CDN 加载 three.js）。
- 输出是多面体网格：STEP 为平面片实体，不是精确的解析曲面 CAD。
- Forma 是 GPL-3.0-or-later，本 skill 整体同样按 GPL-3.0 分发；用户自己写的 `.forma` 脚本和导出的模型归用户所有。
