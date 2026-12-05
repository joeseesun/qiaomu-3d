# Prior-Art Research — qiaomu-3d 0.1.0

Researched: 2026-12-05 with `qiaomu-meta-skill/scripts/research_prior_art.py` (skills.sh + SkillsMP, both catalogs ok, 248 candidate families). Raw output: `reports/prior-art-candidates.json`.

Queries: "3d model generation", "blender modeling", "cad mesh stl export", "openscad parametric".

Metric semantics: skills.sh installs = install telemetry; SkillsMP stars = stars of the *source repository* (not of the skill). Metrics are kept separate and never summed.

## Inspected (source SKILL.md read, nothing executed)

| Candidate | Signal (dated 2026-12-05) | Mechanism learned | Decision |
|---|---|---|---|
| [earthtojake/text-to-cad · cad](https://github.com/earthtojake/text-to-cad/tree/main/skills/cad) | repo 28,104 stars (SkillsMP) | "Start with the task" routing table; version check before first use | **adapt** → SKILL.md 任务路由表; `forma3d.sh --which/--version` |
| [mitsuhiko/agent-stuff · openscad](https://github.com/mitsuhiko/agent-stuff/tree/main/skills/openscad) | repo 3,237 stars (SkillsMP) | Mandatory multi-angle visual validation before delivery; parameters at top | **keep** → 工作流第 4 步"必须看图"; 参数放顶部 |
| [flowful-ai/cad-skill · parametric-3d-printing](https://github.com/flowful-ai/cad-skill) | 383 installs (skills.sh), repo 742 stars | Research real-world dimensions before modeling; explicit Do-NOT-use list; clearance 0.3–0.5 mm | **adapt** → 工作流第 1 步; Excludes; 建模手册·3D 打印 |
| [wrong-nebula/forma · SKILL.md](https://github.com/wrong-nebula/forma/blob/main/SKILL.md) (engine upstream) | engine source | Language reference, verified recipes, strict/--scene rules | **adapt** (GPL, same license) → references/forma-pipe.md, examples/recipes |

## Seen but rejected

- roble3/cc-blender-skill · blender-modeling (5.8K installs): SKILL.md not reachable at the inspected path (HTTP 404) → not studied; Blender dependency is what this skill removes.
- meshy-dev · meshy-3d-generation (5.9K installs), layerai · layer-3d (6.2K installs): paid/API AI mesh generation, a different job (organic, photo→3D); listed as an exclusion instead.
- text-to-cad's build123d + live viewer server and flowful's CadQuery/OpenCASCADE stack: heavy Python installs; rejected in favour of a bundled ~2–3 MB engine.

## Invented here

- Bundled multi-platform runtime with automatic selection (native darwin-arm64 / linux-x86_64 / linux-aarch64, Node WASM fallback), including Linux `forma-mcp` builds the upstream release does not ship.
- `make_viewer.py`: single-file GLB-embedded three.js page with measured stats panel; themes chosen by side-by-side screenshot comparison.
- Field-tested pitfalls (`mirror` unions a copy; `sheet()` tips self-intersect at zero width).

## Missing evidence

- No fair head-to-head output comparison with the inspected candidates.
- Windows WASM path not executed.
