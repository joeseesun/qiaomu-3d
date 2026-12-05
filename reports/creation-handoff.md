# Creation Handoff — qiaomu-3d 0.1.0

## 1. Result

- qiaomu-3d 0.1.0 — 一句话生成水密 3D 模型、渲染、导出，并生成 3D 展示网页；内置 Forma 0.4.5。
- Source: `~/.agents/skills/qiaomu-3d`; license GPL-3.0-or-later (bundles Forma binaries/WASM).

## 2. Reference skills studied

See `reports/prior-art-research.md`: text-to-cad·cad (routing table), mitsuhiko·openscad (mandatory visual validation), flowful·parametric-3d-printing (real-dimension research, exclusions), Forma upstream SKILL.md (language + recipes).

## 3. Absorbed and rejected

- keep: multi-angle visual check before delivery; parameters at top.
- adapt: task routing table; real-world dimension research; print clearances.
- reject: Blender / build123d / CadQuery stacks (heavy installs); paid AI mesh APIs (different job).
- invent: bundled cross-platform runtime selector, Linux forma-mcp builds, single-file web viewer with stats, tested pitfalls.

## 4. Advantages

- [validated advantage] 6/6 examples pass --strict on darwin-arm64 native, Node WASM, linux-aarch64 and linux-x86_64 native (`scripts/smoke_test.sh`); MCP lists 4 tools on each.
- [validated advantage] Trigger eval 18/18 (`reports/trigger-eval.json`).
- [validated advantage] Web viewer: desktop + 390 px mobile screenshots inspected; CDP click test of all buttons with zero page errors.
- [design advantage] No install step on macOS arm64 / Linux; compared with the inspected candidates, no Python CAD stack or Blender is required.
- [hypothesis] Agents produce correct models faster than with bpy/OpenSCAD skills — upstream benchmarks claim this, but no fair comparison was run here (missing evidence).

## 5. Verification and limits

- validate_skill, trigger_eval, smoke_test (4 runtimes), visual checks.
- Missing evidence: Windows run; Intel Mac WASM run; human review.
- Excluded: organic/photo-to-3D generation, Blender project editing, FEA.
