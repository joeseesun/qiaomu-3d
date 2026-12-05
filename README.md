# qiaomu-3d

> 说一句话，拿到能打印、能上网页的 3D 模型，不用装 Blender。
> Describe it in one sentence, get a watertight 3D model, renders, exports and a 3D web page. No Blender required.

[![Stars](https://img.shields.io/github/stars/joeseesun/qiaomu-3d?style=flat-square)](https://github.com/joeseesun/qiaomu-3d/stargazers)
[![Forks](https://img.shields.io/github/forks/joeseesun/qiaomu-3d?style=flat-square)](https://github.com/joeseesun/qiaomu-3d/network/members)
[![Issues](https://img.shields.io/github/issues/joeseesun/qiaomu-3d?style=flat-square)](https://github.com/joeseesun/qiaomu-3d/issues)
[![Last commit](https://img.shields.io/github/last-commit/joeseesun/qiaomu-3d?style=flat-square)](https://github.com/joeseesun/qiaomu-3d/commits)
[![License](https://img.shields.io/badge/license-GPL--3.0--or--later-blue?style=flat-square)](LICENSE)

**[中文](#中文) | [English](#english)**

<img src="examples/paper-plane/web-screenshot.png" alt="用 qiaomu-3d 生成的纸飞机 3D 展示网页：深蓝网格背景上漂浮的白色纸飞机，左下角显示零件数、三角面、尺寸、水密检查结果" width="100%" />

<a name="中文"></a>
## 中文

你让 AI 做个 3D 零件，它要么让你装 1 GB 的 Blender，要么写出一堆 `bpy` 脚本，跑出来的模型还到处是破面。

**qiaomu-3d 把 [Forma](https://github.com/wrong-nebula/forma) 引擎直接打包进 skill**：AI 写一段十几行的参数化脚本，1 到 20 毫秒建好模型，自动检查是否水密，渲染四视图让 AI 自己先看一遍，再按你的用途导出 STL/3MF（打印）、GLB（网页、游戏引擎）、STEP、OBJ 或带尺寸的 SVG 工程图。还能一键生成一个可以拖动旋转的 3D 展示网页，双击就能打开。

上面那架纸飞机就是这么来的：一句"做一个 3D 纸飞机渲染出来做一个网页"，[脚本](examples/paper-plane/paper-plane.forma)只有 20 多行。

### 一行安装

```bash
npx skills add joeseesun/qiaomu-3d
```

### 你可以直接这样说

- "做一个 3D 纸飞机，渲染出来做成网页"
- "帮我建模一个带四个螺丝孔的安装支架，导出 STL，单位 mm"
- "设计一对啮合齿轮，3D 打印用"
- "生成一个陶瓷杯的 3D 模型，给我看预览图"
- "把这个 3D 模型做成一个可以旋转查看的展示网页"

### 样例输出

| 法兰 | 外壳 | 齿轮 | 螺栓 | 杯子 |
|---|---|---|---|---|
| <img src="examples/recipes/flange.png" width="150" alt="五孔法兰"> | <img src="examples/recipes/enclosure.png" width="150" alt="圆角空心外壳"> | <img src="examples/recipes/gears.png" width="150" alt="啮合齿轮"> | <img src="examples/recipes/bolt.png" width="150" alt="六角螺栓"> | <img src="examples/recipes/mug.png" width="150" alt="陶瓷杯"> |

每个样例的 `.forma` 脚本都在 [`examples/recipes/`](examples/recipes)。纸飞机的四视图渲染：

<img src="examples/paper-plane/quad.png" alt="纸飞机四视图：前、右、顶、等轴测" width="520" />

### 你会得到

- `model.forma`：参数化脚本，改一个数字就能重新生成
- `preview.png`：四视图（前、右、顶、等轴测）工作室渲染图，不需要 GPU
- `model.glb` / `.stl` / `.3mf` / `.step` / `.obj` / `.svg`：按用途选
- `index.html`（可选）：单文件 3D 网页，含拖动旋转、线框、截图、下载 GLB，以及零件数、尺寸、水密检查结果面板
- 每次构建的实测数据：水密（`WT=ok`）、非流形边（`NM=0`）、尺寸、体积、耗时

### 前置条件

- [ ] 一个支持 Agent Skills 的 AI 工具（Claude Code、Codex、Cursor、OpenCode、Droid 等）
- [ ] macOS Apple Silicon 或 Linux（x86_64/aarch64）：**什么都不用装**，原生引擎已内置
- [ ] Windows / Intel Mac：需要 Node.js 18+（[nodejs.org](https://nodejs.org) 下载，`node -v` 验证），走内置 WASM 引擎
- [ ] Python 3：仅生成网页时需要（`python3 --version` 验证）

### 安装后验证

```bash
cd ~/.agents/skills/qiaomu-3d
bash scripts/forma3d.sh --version        # forma 0.4.5
bash scripts/smoke_test.sh               # 6 个样例 + MCP + 网页生成，全部 PASS
python3 ~/.agents/skills/qiaomu-meta-skill/scripts/validate_skill.py .   # 可选：包结构校验
```

### 作为 MCP 服务器使用（可选）

```json
{ "mcpServers": { "qiaomu-3d": { "command": "bash", "args": ["/Users/你/.agents/skills/qiaomu-3d/scripts/forma3d.sh", "--mcp"] } } }
```

提供 `eval` / `inspect` / `tx` / `export` 4 个工具，适合多轮交互式改模型。

### Troubleshooting

| 问题 | 解决方法 |
|---|---|
| `no runtime for ...` | 你的平台没有内置原生引擎，安装 Node.js 18+ 后会自动切到 WASM |
| `Permission denied` / 二进制无法执行 | 脚本会自动补执行权限，或复制到 `$TMPDIR` 运行；仍失败就用 `FORMA_RUNTIME=wasm` |
| macOS 提示"无法验证开发者" | 执行 `xattr -dr com.apple.quarantine ~/.agents/skills/qiaomu-3d/vendor`，或者用 `FORMA_RUNTIME=wasm` |
| 退出码 3 / `invariant violation` | 模型不水密，已自动回滚；让 AI 按报错坐标修改脚本，不要关闭 `--strict` |
| 多零件只导出了一个 | 导出时要加 `--scene` |
| 网页一片空白 | three.js 从 CDN 加载，检查网络；离线环境打不开网页，但 GLB/PNG 不受影响 |

### 限制

- 生成的是多面体网格；STEP 是平面片实体，不是带 NURBS 的精确 CAD。
- 擅长机械件、日用品、折纸、建筑小品这类几何体；写实人物、生物雕刻、照片转 3D 请用 Meshy、TRELLIS 这类 AI 生成工具。
- 网页查看器打开时需要联网加载 three.js。

### 致谢与许可

- 3D 引擎：[Forma](https://github.com/wrong-nebula/forma)，作者 wrong-nebula，GPL-3.0-or-later。本 skill 内置了 Forma 0.4.5 的原生二进制和 WASM，因此整个仓库同样以 **GPL-3.0-or-later** 发布，见 [LICENSE](LICENSE)；Forma 源码地址与构建来源见 [`vendor/forma/NOTICE.md`](vendor/forma/NOTICE.md)。
- 你用它写的 `.forma` 脚本和导出的模型归你所有。
- 本 skill 的封装、脚本和文档：Copyright (c) 向阳乔木。

[![Star History](https://api.star-history.com/svg?repos=joeseesun/qiaomu-3d&type=Date)](https://star-history.com/#joeseesun/qiaomu-3d&Date)

---

<!-- qiaomu-profile:start -->
## 关于向阳乔木

向阳乔木（乔向阳 / Joe）是一位实践型 AI 产品与内容创作者，长期把前沿 AI 变化转译成可复用的工作流、产品判断、AI 编程实践、AI 搜索实践和 GEO/AI 营销方法。

- 个人网站: https://qiaomu.ai
- 博客: https://blog.qiaomu.ai
- X: https://x.com/vista8
- GitHub: https://github.com/joeseesun/
- 微信公众号: 向阳乔木推荐看

### 支持与关注

| 打赏支持 | 微信公众号 |
|---|---|
| <img src="assets/qiaomu-profile/qiaomu_reward_qr.png" alt="向阳乔木打赏二维码" width="180" /> | <img src="assets/qiaomu-profile/qiaomu_wechat_public_account_qr.jpg" alt="向阳乔木推荐看公众号二维码" width="180" /> |
| 感谢支持乔木持续分享 AI 实践 | 扫码关注「向阳乔木推荐看」 |

<!-- qiaomu-profile:end -->

<a name="english"></a>
## English

Ask an AI for a 3D part and you usually get a 1 GB Blender install or a pile of fragile `bpy` code.

**qiaomu-3d bundles the [Forma](https://github.com/wrong-nebula/forma) engine inside the skill.** Your agent writes a short parametric script, Forma builds it in 1–20 ms with strict watertight checks, renders a 4-view preview for the agent to inspect, and exports STL/3MF (printing), GLB (web, game engines), STEP, OBJ or a dimensioned SVG blueprint. It can also produce a single-file interactive 3D web page.

```bash
npx skills add joeseesun/qiaomu-3d
```

Try saying:

- "Make a 3D paper airplane, render it and build a web page for it"
- "Model a mounting bracket with four screw holes, export STL in mm"
- "Make a 3D model of a hex bolt and export glb"

**Prerequisites**

- [ ] An Agent Skills compatible tool (Claude Code, Codex, Cursor, OpenCode, Droid, ...)
- [ ] macOS Apple Silicon or Linux x86_64/aarch64: nothing to install, native engine bundled
- [ ] Windows / Intel Mac: Node.js 18+ for the bundled WASM engine
- [ ] Python 3 for the web viewer generator

**Verify**: `bash scripts/smoke_test.sh` runs all examples, the MCP server and the viewer generator.

**Troubleshooting**: see the table in the Chinese section above. In short: install Node 18+ if no runtime is found, use `FORMA_RUNTIME=wasm` if a native binary will not execute, never disable `--strict`, and pass `--scene` for multi-part exports.

## License

GPL-3.0-or-later, because the skill ships Forma's binaries and WASM (see [LICENSE](LICENSE) and [vendor/forma/NOTICE.md](vendor/forma/NOTICE.md)). Forma is by wrong-nebula: https://github.com/wrong-nebula/forma. Scripts you write and models you export are yours.
