# Forma-Pipe 语言速查

本页改编自 Forma 上游 `SKILL.md` / `forma spec`（[wrong-nebula/forma](https://github.com/wrong-nebula/forma)，GPL-3.0-or-later）。完整、最新的语法以 `bash <skill>/scripts/forma3d.sh spec` 为准；进阶主题用 `spec --topic deform|curves|uv|remesh|scene`。

## 基本规则

- 写法：`name = expr | op | op`，可以跨行接 `|`。坐标 Z 向上，默认单位米；`units("mm")` 切换单位（`.3mf`/`.step` 会带上单位，`.glb` 统一换算成米）。
- 图元默认以原点为中心；用 `at=(x,y,z)` 或 `z0=Z` 定位，`at=[(...), ...]` 表示批量放置。
- 标量会持久化（MCP 多轮之间也保留）；`def f(a, b=1) = expr` 定义宏；`[expr for i in range(n)]` 是列表推导。
- 以 `_` 开头的名字只是局部辅助，不会进入场景导出；`del("name")` 删除零件。
- 数学函数：`+ - * / sqrt sin cos tan asin acos atan atan2 abs pi`。`#` 开头为注释。

## 图元

| 图元 | 说明 |
|---|---|
| `box(sx, sy, sz)` | 长方体 |
| `cyl(r, h, segs=32, axis=z)` | 圆柱；`segs=6` 得到六角柱 |
| `cone(r0, r1, h)` / `sphere(r)` / `torus(R, r)` / `pipe(ro, ri, h)` | 圆台、球、圆环、管 |
| `extrude2d([(x,y),...], z0, z1, holes=)` | 2D 多边形拉伸 |
| `revolve([(r,z),...], segs=32)` | 绕 Z 车削 |
| `loft([(z,[(x,y),...]),...])` | 多截面放样 |
| `sheet([[(x,y,z),...],...], t=0.02, closed=false)` | 点阵曲面加厚成薄片（纸、布、壳） |
| `gear(z, module=, h=, bore=)` | 渐开线直齿轮 |
| `thread(r0, r1, pitch, turns)` | 螺纹 |
| `arc_tube(center=, rx=, rz=, start=, end=, r=)` / `tube([(x,y,z),...], r=)` | 弧形把手 / 折线扫掠管 |
| `text3d("文字", height=, depth=)` | 立体文字 |
| `load("file.glb\|obj\|stl")` | 导入网格 |

## 操作

- 布尔：`add(b, at=)`、`cut(b, at=)`、`intersect(b)`。
- 特征：`bevel(vertical|top_rim|bottom_rim|outer_rim|sharp|all, w, segs=)`、`shell(t, open_top=true)`、`subsurf(1, crease=false)`、`extrude(top|bottom|sides|all, d)`、`inset(faces, amt, depth=)`。
- 阵列：`array(n, step)`、`radial(n, r=, axis=z)`、`mirror(x|y|z)`（会并入镜像副本）。
- 变换：`move(x,y,z)`、`rot(rx,ry,rz)`（单位为度）、`scale(sx,sy,sz)`、`on(base)`、`align(axis, min|center|max, v)`、`align_z0(z)`。
- 材质：`mat("name", color=(r,g,b[,a]), metallic=, roughness=, alpha=, emissive=, transmission=, ior=, double_sided=)`，颜色按 sRGB 0..1 给出。
- 查询：`section(part, z)`（截面环数与面积）、`clearance(a, b)`（最小距离，结果为 CLEAR/CONTACT/INTERSECTING）、`features(part)`（平面、孔、壁厚）。

## CLI

```bash
F="bash <skill>/scripts/forma3d.sh"
$F eval --strict --critique --scene --out a.glb --render a.png --view quad|iso|front|top --size 1024 --draw a.svg [--json] model.forma
$F render --scene --view iso --out a.png model.forma
$F lint --json model.forma
$F inspect part.stl        # 仅原生运行时
```

退出码：`0` 成功，`1` 脚本或 IO 错误，`2` 参数错误，`3` 水密/流形校验失败（已自动回滚）。

## MCP

本 skill 自带 MCP 服务器，客户端配置示例（路径换成 skill 的绝对路径）：

```json
{ "mcpServers": { "qiaomu-3d": { "command": "bash", "args": ["/abs/path/qiaomu-3d/scripts/forma3d.sh", "--mcp"] } } }
```

提供 4 个工具：`eval`（传 `out: ["p.png", "m.glb"]` 可在一轮内完成构建、渲染和导出）、`inspect`（`part:` / `lint: true` / `topic:`）、`tx`（checkpoint/rollback/undo/reset）、`export`（`paths: [...]`、`scene: true`、`view:`）。
