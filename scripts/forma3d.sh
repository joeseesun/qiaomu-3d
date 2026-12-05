#!/usr/bin/env bash
# Run the bundled Forma engine, picking the fastest runtime for this machine.
#   bash scripts/forma3d.sh eval --strict --scene --out part.glb --render part.png model.forma
#   bash scripts/forma3d.sh --mcp          # stdio MCP server
#   bash scripts/forma3d.sh --which        # print the runtime that would be used
# Overrides: FORMA_BIN=/path/to/forma, FORMA_RUNTIME=native|wasm
set -euo pipefail

here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
vendor="$(cd "$here/../vendor/forma" && pwd)"

tool="forma"
which_only=0
while (( $# )); do
  case "$1" in
    --mcp) tool="forma-mcp"; shift ;;
    --which) which_only=1; shift ;;
    *) break ;;
  esac
done

case "$(uname -s)-$(uname -m)" in
  Darwin-arm64) plat="darwin-arm64" ;;
  Linux-x86_64) plat="linux-x86_64" ;;
  Linux-aarch64 | Linux-arm64) plat="linux-aarch64" ;;
  *) plat="" ;;
esac

run() {
  if [[ $which_only == 1 ]]; then echo "$*"; exit 0; fi
  exec "$@"
}

# Installers such as `npx skills add` can drop the executable bit; restore it, or run a
# temp copy when the skill directory is read-only or mounted noexec.
runnable() {
  local bin="$1"
  [[ -f "$bin" ]] || return 1
  [[ -x "$bin" ]] || chmod +x "$bin" 2>/dev/null || true
  # </dev/null: under MCP, stdin is the client's JSON-RPC stream and must not be consumed.
  if "$bin" --version </dev/null >/dev/null 2>&1; then echo "$bin"; return 0; fi
  local tmp="${TMPDIR:-/tmp}/qiaomu-3d-$(id -u)/$(basename "$(dirname "$bin")")"
  mkdir -p "$tmp" && cp "$bin" "$tmp/" && chmod +x "$tmp/$(basename "$bin")"
  "$tmp/$(basename "$bin")" --version </dev/null >/dev/null 2>&1 && echo "$tmp/$(basename "$bin")"
}

if [[ -n "${FORMA_BIN:-}" ]]; then
  if [[ $tool == "forma-mcp" ]]; then run "$(dirname "$FORMA_BIN")/forma-mcp" "$@"; fi
  run "$FORMA_BIN" "$@"
fi

if [[ "${FORMA_RUNTIME:-}" != "wasm" && -n $plat ]]; then
  if bin="$(runnable "$vendor/native/$plat/$tool")"; then run "$bin" "$@"; fi
fi

if [[ "${FORMA_RUNTIME:-}" == "native" ]]; then
  echo "qiaomu-3d: no bundled native '$tool' for $(uname -s)-$(uname -m); unset FORMA_RUNTIME to use WASM" >&2
  exit 2
fi

if command -v node >/dev/null 2>&1; then
  major="$(node -p 'process.versions.node.split(".")[0]')"
  if (( major >= 18 )); then
    if [[ $tool == "forma-mcp" ]]; then run node "$vendor/bin/forma-mcp.mjs" "$@"; fi
    run node "$vendor/bin/forma.mjs" "$@"
  fi
  echo "qiaomu-3d: Node.js $major found, the WASM runtime needs Node 18+" >&2
  exit 2
fi

echo "qiaomu-3d: no runtime for $(uname -s)-$(uname -m). Install Node.js 18+ (https://nodejs.org) to use the bundled WASM engine." >&2
exit 2
