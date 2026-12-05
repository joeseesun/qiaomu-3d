#!/usr/bin/env python3
"""Turn a Forma .glb export into a single-file interactive 3D web page.

The GLB is embedded as base64 so the page opens straight from disk (file://) with no
local server; three.js loads from a CDN, so viewing needs network access once.

    python3 scripts/make_viewer.py model.glb -o index.html \
        --title "纸飞机" --subtitle "Forma · sheet()" --obs obs.json --theme paper --motion float
"""

from __future__ import annotations

import argparse
import base64
import html
import json
import sys
from pathlib import Path

THREE_VERSION = "0.170.0"

THEMES = {
    "paper": {
        "bg": "radial-gradient(120% 90% at 50% 20%, #fbf8f1 0%, #f1ebdf 55%, #e6dccb 100%)",
        "ink": "#2b2620", "muted": "#7a6f60", "accent": "#d2492a", "panel": "rgba(255,252,246,.72)",
        "line": "rgba(43,38,32,.12)", "font": "'Songti SC','Noto Serif SC','Source Han Serif SC',Georgia,serif",
        "ground": "#e9e0cf", "shadow": 0.14, "exposure": 0.92, "env": 0.45, "grid": False,
    },
    "studio": {
        "bg": "linear-gradient(180deg, #f4f5f7 0%, #dfe2e7 100%)",
        "ink": "#1d2025", "muted": "#6b717c", "accent": "#2f6bff", "panel": "rgba(255,255,255,.7)",
        "line": "rgba(29,32,37,.1)", "font": "-apple-system,'PingFang SC','Helvetica Neue',Arial,sans-serif",
        "ground": "#d9dce2", "shadow": 0.16, "exposure": 0.95, "env": 0.5, "grid": False,
    },
    "night": {
        "bg": "radial-gradient(120% 90% at 50% 15%, #1b2a4a 0%, #0f1830 60%, #090f20 100%)",
        "ink": "#e9eefc", "muted": "#8b98b8", "accent": "#7fd1ff", "panel": "rgba(16,26,50,.66)",
        "line": "rgba(233,238,252,.12)", "font": "'SF Mono','JetBrains Mono',Menlo,'PingFang SC',monospace",
        "ground": "#0f1830", "shadow": 0.38, "exposure": 1.05, "env": 0.6, "grid": True,
    },
}

TEMPLATE = r"""<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>__TITLE__</title>
<style>
  :root { --ink: __INK__; --muted: __MUTED__; --accent: __ACCENT__; --panel: __PANEL__; --line: __LINE__; }
  * { box-sizing: border-box; }
  html, body { margin: 0; height: 100%; }
  body { background: __BG__; color: var(--ink); font-family: __FONT__; overflow: hidden; }
  #stage { position: fixed; inset: 0; }
  canvas { display: block; outline: none; touch-action: none; }
  header { position: fixed; top: clamp(20px, 5vh, 48px); left: clamp(20px, 5vw, 64px); max-width: min(560px, 80vw); pointer-events: none; }
  .eyebrow { font-size: 12px; letter-spacing: .22em; text-transform: uppercase; color: var(--accent); margin: 0 0 12px; }
  h1 { font-size: clamp(36px, 6vw, 72px); line-height: 1.02; margin: 0; font-weight: 600; letter-spacing: -.01em; text-wrap: balance; }
  .sub { margin: 14px 0 0; font-size: 15px; line-height: 1.6; color: var(--muted); max-width: 42ch; text-wrap: pretty; }
  .stats { position: fixed; left: clamp(20px, 5vw, 64px); bottom: clamp(20px, 5vh, 44px); display: grid; grid-template-columns: repeat(2, auto); gap: 6px 22px;
           padding: 14px 18px; background: var(--panel); border: 1px solid var(--line); border-radius: 12px; backdrop-filter: blur(10px); -webkit-backdrop-filter: blur(10px);
           font-size: 12px; font-variant-numeric: tabular-nums; }
  .stats dt { color: var(--muted); }
  .stats dd { margin: 0; text-align: right; }
  .stats .ok { color: #2e9d5b; }
  .tools { position: fixed; right: clamp(20px, 5vw, 64px); bottom: clamp(20px, 5vh, 44px); display: flex; gap: 8px; flex-wrap: wrap; justify-content: flex-end; }
  button, a.btn { font: inherit; font-size: 13px; color: var(--ink); background: var(--panel); border: 1px solid var(--line); border-radius: 999px;
           padding: 9px 16px; cursor: pointer; text-decoration: none; backdrop-filter: blur(10px); -webkit-backdrop-filter: blur(10px); transition: border-color .2s, color .2s; }
  button:hover, a.btn:hover { border-color: var(--accent); color: var(--accent); }
  button:focus-visible, a.btn:focus-visible { outline: 2px solid var(--accent); outline-offset: 2px; }
  button[aria-pressed="true"] { border-color: var(--accent); color: var(--accent); }
  .hint { position: fixed; right: clamp(20px, 5vw, 64px); top: clamp(24px, 5vh, 52px); font-size: 12px; color: var(--muted); }
  #err { position: fixed; inset: auto 0 45% 0; text-align: center; color: var(--muted); font-size: 14px; display: none; }
  @media (max-width: 640px) {
    .stats, .hint { display: none; }
    header { right: 20px; max-width: none; }
    .sub { max-width: none; font-size: 14px; }
    .tools { left: 16px; right: 16px; justify-content: center; }
    button, a.btn { padding: 8px 12px; }
  }
  @media (prefers-reduced-motion: reduce) { button, a.btn { transition: none; } }
</style>
<script type="importmap">
{ "imports": {
  "three": "https://cdn.jsdelivr.net/npm/three@__THREE__/build/three.module.js",
  "three/addons/": "https://cdn.jsdelivr.net/npm/three@__THREE__/examples/jsm/"
} }
</script>
</head>
<body>
<div id="stage" aria-label="__TITLE__ 3D 模型，可拖动旋转、滚轮缩放"></div>
<header>
  <p class="eyebrow">__EYEBROW__</p>
  <h1>__TITLE__</h1>
  <p class="sub">__SUBTITLE__</p>
</header>
<div class="hint">拖动旋转 · 滚轮缩放 · 右键平移</div>
<dl class="stats" id="stats"></dl>
<div class="tools">
  <button id="spin" aria-pressed="false">自动旋转</button>
  <button id="wire" aria-pressed="false">线框</button>
  <button id="reset">重置视角</button>
  <button id="shot">保存截图</button>
  <a class="btn" id="dl" download="__FILENAME__">下载 GLB</a>
</div>
<div id="err">3D 引擎加载失败：请检查网络（three.js 从 CDN 加载）。</div>
<script type="module">
import * as THREE from "three";
import { OrbitControls } from "three/addons/controls/OrbitControls.js";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";
import { RoomEnvironment } from "three/addons/environments/RoomEnvironment.js";

const GLB_B64 = "__GLB__";
const STATS = __STATS__;
const THEME = __THEME_JSON__;
const MOTION = "__MOTION__";

const bytes = Uint8Array.from(atob(GLB_B64), c => c.charCodeAt(0));
const blobUrl = URL.createObjectURL(new Blob([bytes], { type: "model/gltf-binary" }));
document.getElementById("dl").href = blobUrl;

const statsEl = document.getElementById("stats");
for (const [k, v, cls] of STATS) {
  const dt = document.createElement("dt"); dt.textContent = k;
  const dd = document.createElement("dd"); dd.textContent = v; if (cls) dd.className = cls;
  statsEl.append(dt, dd);
}
if (!STATS.length) statsEl.remove();

const stage = document.getElementById("stage");
const renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true, preserveDrawingBuffer: true });
renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
renderer.setSize(innerWidth, innerHeight);
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = THEME.exposure;
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.VSMShadowMap;
stage.append(renderer.domElement);

const scene = new THREE.Scene();
const pmrem = new THREE.PMREMGenerator(renderer);
scene.environment = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;
scene.environmentIntensity = THEME.env;

const camera = new THREE.PerspectiveCamera(35, innerWidth / innerHeight, 0.001, 1000);
const controls = new OrbitControls(camera, renderer.domElement);
controls.enableDamping = true;
controls.autoRotateSpeed = 1.2;

scene.add(new THREE.HemisphereLight(0xffffff, 0x6f6658, 0.35));
const sun = new THREE.DirectionalLight(0xfff4e6, 2.8);
sun.castShadow = true;
sun.shadow.mapSize.set(2048, 2048);
sun.shadow.radius = 14;
sun.shadow.blurSamples = 20;
const rim = new THREE.DirectionalLight(0xdfe8ff, 0.9);
scene.add(rim);
scene.add(sun);

const pivot = new THREE.Group();
scene.add(pivot);
let home = null, model = null, groundY = 0, size = 1;

new GLTFLoader().load(blobUrl, gltf => {
  model = gltf.scene;
  model.traverse(o => { if (o.isMesh) { o.castShadow = true; o.receiveShadow = true; } });
  const box = new THREE.Box3().setFromObject(model);
  const center = box.getCenter(new THREE.Vector3());
  const dims = box.getSize(new THREE.Vector3());
  size = Math.max(dims.x, dims.y, dims.z) || 1;
  model.position.sub(center);
  pivot.add(model);
  groundY = -dims.y / 2 - size * (MOTION === "float" ? 0.28 : 0.02);

  const ground = new THREE.Mesh(new THREE.PlaneGeometry(size * 12, size * 12), new THREE.ShadowMaterial({ opacity: THEME.shadow }));
  ground.rotation.x = -Math.PI / 2; ground.position.y = groundY; ground.receiveShadow = true;
  scene.add(ground);
  if (THEME.grid) {
    const grid = new THREE.GridHelper(size * 8, 32, THEME.accent, THEME.accent);
    grid.material.transparent = true; grid.material.opacity = 0.14; grid.position.y = groundY + size * 0.001;
    scene.add(grid);
  }

  sun.position.set(size * 1.4, size * 2.0, size * 0.4);
  rim.position.set(-size * 1.2, size * 0.6, -size * 1.0);
  // A tight frustum leaves a VSM light-leak streak on the ground where it ends.
  const sc = sun.shadow.camera; sc.left = sc.bottom = -size * 3; sc.right = sc.top = size * 3; sc.near = size * 0.05; sc.far = size * 8; sc.updateProjectionMatrix();
  sun.shadow.bias = -0.0005;

  camera.near = size / 100; camera.far = size * 100; camera.updateProjectionMatrix();
  controls.minDistance = size * 0.4; controls.maxDistance = size * 8;
  fitHome();
  resetView();
}, undefined, () => { document.getElementById("err").style.display = "block"; });

// Portrait screens need the camera farther back so the model's long axis still fits.
function fitHome() {
  const dist = size * 1.9 * Math.max(1, 1.3 / camera.aspect);
  const narrow = camera.aspect < 1;
  home = { pos: new THREE.Vector3(dist * 0.62, dist * 0.42, dist * 0.78), target: new THREE.Vector3(narrow ? 0 : size * -0.18, narrow ? -size * 0.08 : 0, 0) };
}

function resetView() {
  if (!home) return;
  camera.position.copy(home.pos); controls.target.copy(home.target); controls.update();
}

const reduced = matchMedia("(prefers-reduced-motion: reduce)").matches;
const clock = new THREE.Clock();
renderer.setAnimationLoop(() => {
  const t = clock.getElapsedTime();
  if (model && !reduced) {
    if (MOTION === "float") {
      pivot.position.y = Math.sin(t * 1.1) * size * 0.035;
      pivot.rotation.z = Math.sin(t * 0.9) * 0.045;
      pivot.rotation.x = Math.sin(t * 0.7 + 1) * 0.06;
    } else if (MOTION === "spin") {
      pivot.rotation.y = t * 0.35;
    }
  }
  controls.update();
  renderer.render(scene, camera);
});

addEventListener("resize", () => {
  camera.aspect = innerWidth / innerHeight; camera.updateProjectionMatrix();
  if (home) fitHome();
  renderer.setSize(innerWidth, innerHeight);
});

const toggle = (id, fn) => {
  const b = document.getElementById(id);
  b.addEventListener("click", () => { const on = b.getAttribute("aria-pressed") !== "true"; b.setAttribute("aria-pressed", String(on)); fn(on); });
};
toggle("spin", on => { controls.autoRotate = on; });
toggle("wire", on => { model?.traverse(o => { if (o.isMesh) o.material.wireframe = on; }); });
document.getElementById("reset").addEventListener("click", resetView);
document.getElementById("shot").addEventListener("click", () => {
  renderer.render(scene, camera);
  const a = document.createElement("a"); a.href = renderer.domElement.toDataURL("image/png"); a.download = "__STEM__.png"; a.click();
});
</script>
</body>
</html>
"""


def fmt(v: float) -> str:
    return f"{v:,.1f}" if abs(v) < 1000 else f"{v:,.0f}"


def stats_from_obs(obs: dict, unit: str) -> list[list[str]]:
    parts = obs.get("parts") or {}
    if not parts:
        return []
    lo = [min(p["bbox_min"][i] for p in parts.values()) for i in range(3)]
    hi = [max(p["bbox_max"][i] for p in parts.values()) for i in range(3)]
    size = " × ".join(fmt(hi[i] - lo[i]) for i in range(3))
    faces = sum(p.get("tris", p.get("faces", 0)) for p in parts.values())
    watertight = all(p.get("watertight") and p.get("non_manifold_edges", 0) == 0 for p in parts.values())
    rows = [
        ["零件", str(len(parts))],
        ["三角面", f"{faces:,}"],
        [f"尺寸 ({unit})", size],
        ["水密检查", "通过" if watertight else "未通过", "ok" if watertight else ""],
    ]
    if "elapsed_ms" in obs:
        rows.append(["建模耗时", f"{obs['elapsed_ms']:.1f} ms"])
    return rows


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("glb", type=Path)
    ap.add_argument("-o", "--out", type=Path, required=True)
    ap.add_argument("--title", default="")
    ap.add_argument("--subtitle", default="")
    ap.add_argument("--eyebrow", default="Made with Forma · qiaomu-3d")
    ap.add_argument("--obs", type=Path, help="JSON from `forma eval --json`, shown as a stats panel")
    ap.add_argument("--unit", default="mm", help="model unit label for the size row")
    ap.add_argument("--theme", choices=sorted(THEMES), default="night")
    ap.add_argument("--motion", choices=["float", "spin", "none"], default="float")
    args = ap.parse_args()

    if not args.glb.is_file() or args.glb.read_bytes()[:4] != b"glTF":
        print(f"make_viewer: {args.glb} is not a binary glTF (.glb) file", file=sys.stderr)
        return 1
    stats: list[list[str]] = []
    if args.obs:
        stats = stats_from_obs(json.loads(args.obs.read_text(encoding="utf-8")), args.unit)

    theme = THEMES[args.theme]
    title = args.title or args.glb.stem
    page = TEMPLATE
    for key, value in {
        "__TITLE__": html.escape(title),
        "__SUBTITLE__": html.escape(args.subtitle),
        "__EYEBROW__": html.escape(args.eyebrow),
        "__FILENAME__": html.escape(args.glb.name),
        "__STEM__": html.escape(args.glb.stem),
        "__BG__": theme["bg"], "__INK__": theme["ink"], "__MUTED__": theme["muted"], "__ACCENT__": theme["accent"],
        "__PANEL__": theme["panel"], "__LINE__": theme["line"], "__FONT__": theme["font"],
        "__THREE__": THREE_VERSION,
        "__MOTION__": args.motion,
        "__THEME_JSON__": json.dumps({k: theme[k] for k in ("accent", "shadow", "exposure", "env", "grid")}),
        "__STATS__": json.dumps(stats, ensure_ascii=False),
        "__GLB__": base64.b64encode(args.glb.read_bytes()).decode("ascii"),
    }.items():
        page = page.replace(key, value)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(page, encoding="utf-8")
    print(f"wrote {args.out} ({args.out.stat().st_size / 1024:.0f} KB, theme={args.theme}, motion={args.motion})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
