# 建模手册

所有配方都在 `examples/` 里，并经过 `scripts/smoke_test.sh` 在原生和 WASM 两种运行时下的严格模式验证。

## 通用流程

1. 先写参数，再写几何：尺寸、壁厚、数量都放成顶部标量。
2. 一个零件一个名字；装配体每个零件单独命名，用 `--scene` 一起导出，不要为了导出把零件 `add` 成一个。
3. 每次改完都看 `WT=ok NM=0 B=0` 和 `size`，再看渲染图。

## 已验证配方

| 文件 | 演示 | 关键技巧 |
|---|---|---|
| `examples/recipes/flange.forma` | 五孔法兰 | 刀具比板高；批量 `cut(at=[...])`；`section()` 查截面 |
| `examples/recipes/enclosure.forma` | 圆角空心外壳 | 先 `bevel(vertical)` 再 `shell(open_top=true)` |
| `examples/recipes/gears.forma` | 啮合齿轮对（mm） | 中心距 `m*(z1+z2)/2`，偶数齿转 `180/z2`；`clearance` 结果为 CLEAR |
| `examples/recipes/bolt.forma` | 六角螺栓 | `thread` + 头部重叠后合并 |
| `examples/recipes/mug.forma` | 陶瓷杯 | `shell` 杯身 + `arc_tube` 把手 |
| `examples/paper-plane/paper-plane.forma` | 纸飞机 | `sheet()` 折纸，左右两半分别生成 |

## 薄片与折纸

纸、布、薄板、扇叶这类东西用 `sheet()`，不要用 `box` 去拼：

- 沿长度方向取 n 个站位，每个站位给一条截面折线，例如纸飞机的截面是"龙骨底 → 中央折痕 → 机翼外缘 → 小翼尖"。
- 截面里的每个折点就是一条折痕；折角由相邻点的方向决定。
- 尖端（机头、叶尖）不能缩到 0，否则加厚后会自相交，要给 `span`、`keel` 等留最小值。
- 对称件用一个符号参数 `s=±1` 分别生成两半，并留 1–2 mm 间隙；不要用 `mirror(y)`，它会把镜像副本并进同一个零件。
- 薄片的 `THIN_WALL` lint 属于正常现象，交付时说明即可。

## 3D 打印

- 开头写 `units("mm")`；有配合要求的孔用 `segs=64`。外部配合尺寸留 0.3–0.5 mm 余量。
- FDM 壁厚不低于 1.2 mm（0.4 喷嘴打三圈），否则 `THIN_WALL` 就是真问题。
- 先做功能面（配合面、孔），再做装饰（倒角、文字）。导出 `.3mf`（带单位、支持多零件）或 `.stl`。

## 常见报错

| 报错 | 原因 | 处理 |
|---|---|---|
| `self-intersecting surface` | 薄片尖端截面太小，或 shell/bevel 太厚 | 加大最小截面，或减小厚度 |
| `FLOATING_SHELL` | 一个零件里有多个不相连的壳（常见于 `mirror`） | 拆成多个命名零件，或让它们重叠后合并 |
| `PART_INTERSECTION` | 两个零件互相穿插 | 调整位置，用 `clearance` 确认结果为 CLEAR |
| 只导出了一个零件 | 没加 `--scene` | 加 `--scene` |
| 退出码 3 | 结果不水密，已回滚 | 看 ERR 行给出的坐标，修脚本后重跑 |
