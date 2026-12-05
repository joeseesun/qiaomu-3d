# Bundled Forma engine

This directory redistributes [Forma](https://github.com/wrong-nebula/forma) 0.4.5 by wrong-nebula under the GNU General Public License v3.0 or later (see `LICENSE` in this directory).

Corresponding source: https://github.com/wrong-nebula/forma at commit `afa9ca56b33616542f741b6ebda256ad27cc92d1` (tag `v0.4.5`).

| Path | Origin |
|---|---|
| `native/darwin-arm64/forma`, `forma-mcp` | Built from the commit above with `cargo build --release`, then `strip -x` and ad-hoc `codesign` |
| `native/linux-x86_64/forma` | GitHub Release `v0.4.5`, asset `forma-linux-x86_64-musl.tar.gz` |
| `native/linux-aarch64/forma` | GitHub Release `v0.4.5`, asset `forma-linux-aarch64-musl.tar.gz` |
| `native/linux-*/forma-mcp` | Built from the commit above in `rust:1-alpine` (static musl) with `cargo build --release -p forma-mcp`, then `strip`; upstream releases do not ship a Linux `forma-mcp` |
| `bin/`, `lib/`, `wasm/forma.wasm`, `package.json` | Unmodified npm package files (`forma-3d` 0.4.5) from the commit above |

To rebuild the native binary yourself:

```bash
git clone https://github.com/wrong-nebula/forma.git && cd forma && git checkout v0.4.5
cargo build --release   # target/release/forma, target/release/forma-mcp
```
