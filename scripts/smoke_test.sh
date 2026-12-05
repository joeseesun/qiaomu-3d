#!/usr/bin/env bash
# Smoke-test the bundled engine: every example must build strictly on each available runtime,
# export GLB/PNG, and the MCP server must list its four tools.
#   bash scripts/smoke_test.sh            # all runtimes available here
#   FORMA_RUNTIME=wasm bash scripts/smoke_test.sh
set -uo pipefail
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
root="$(cd "$here/.." && pwd)"
out="$(mktemp -d "${TMPDIR:-/tmp}/qiaomu-3d-smoke.XXXXXX")"
fail=0

runtimes=("${FORMA_RUNTIME:-}")
if [[ -z "${FORMA_RUNTIME:-}" ]]; then
  runtimes=(native)
  command -v node >/dev/null 2>&1 && runtimes+=(wasm)
fi

for rt in "${runtimes[@]}"; do
  if ! FORMA_RUNTIME=$rt bash "$here/forma3d.sh" --version >/dev/null 2>&1; then
    echo "SKIP $rt: runtime not available on $(uname -s)-$(uname -m)"
    continue
  fi
  echo "== runtime: $rt ($(FORMA_RUNTIME=$rt bash "$here/forma3d.sh" --which))"
  for f in "$root"/examples/recipes/*.forma "$root"/examples/paper-plane/paper-plane.forma; do
    name="$(basename "$f" .forma)"
    if log="$(FORMA_RUNTIME=$rt bash "$here/forma3d.sh" eval --strict --scene \
        --out "$out/$rt-$name.glb" --render "$out/$rt-$name.png" "$f" 2>&1)" \
       && [[ -s "$out/$rt-$name.glb" && -s "$out/$rt-$name.png" ]] \
       && ! grep -q "WT=fail\|NM=[1-9]" <<<"$log"; then
      echo "PASS $name  $(head -n1 <<<"$log")"
    else
      echo "FAIL $name"; echo "$log" | sed 's/^/    /'; fail=1
    fi
  done
  tools="$(printf '%s\n%s\n' '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{}}' \
      '{"jsonrpc":"2.0","id":2,"method":"tools/list","params":{}}' \
      | FORMA_RUNTIME=$rt bash "$here/forma3d.sh" --mcp 2>/dev/null | grep -o '"name":"[a-z]*"' | sort -u | tr '\n' ' ')"
  for t in eval inspect tx export; do
    grep -q "\"name\":\"$t\"" <<<"$tools" || { echo "FAIL mcp: tool '$t' missing ($tools)"; fail=1; }
  done
  [[ -n $tools && $fail == 0 ]] && echo "PASS mcp tools: $tools"
done

if ! command -v python3 >/dev/null 2>&1; then
  echo "SKIP make_viewer: python3 not installed (only needed for web pages)"
elif python3 "$here/make_viewer.py" "$out/${runtimes[0]}-paper-plane.glb" -o "$out/viewer.html" --title smoke >/dev/null \
   && grep -q "GLB_B64" "$out/viewer.html"; then
  echo "PASS make_viewer -> $out/viewer.html"
else
  echo "FAIL make_viewer"; fail=1
fi

echo "artifacts: $out"
exit $fail
