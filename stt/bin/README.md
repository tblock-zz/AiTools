# Fertige TinyASR-Bibliothek für Windows

`windows-x64/tinyasr.dll` ist die unveränderte Bibliothek [TinyASR](https://github.com/dkaraush/tinyasr), Lizenz
Apache 2.0 (`windows-x64/LICENSE`). `src/setupTinyAsr.py` kopiert sie, damit unter Windows kein Rust nötig ist.

- **Quellstand:** Commit `c2e03f26442ab2e4b9e14c3919a85eede2f86d84`, derselbe wie `COMMIT` in `src/setupTinyAsr.py`
- **Gebaut mit:** Rust 1.100.1 und `mingw-w64` unter Ubuntu 24.04
- **SHA-256:** `0e879abc1a0e24050ae678bd343d48d65d0da8322f31361671770f027ab50fc6`

Neu bauen (unter Linux, im TinyASR-Quellordner):

```bash
sudo apt-get install -y gcc-mingw-w64-x86-64
rustup target add x86_64-pc-windows-gnu
export CARGO_TARGET_X86_64_PC_WINDOWS_GNU_LINKER=x86_64-w64-mingw32-gcc
export RUSTFLAGS="--remap-path-prefix=$PWD=tinyasr --remap-path-prefix=$HOME=home -C strip=symbols"
cargo rustc --release --lib --features c-api --crate-type cdylib --target x86_64-pc-windows-gnu
```

Danach DLL, Commit und SHA-256 hier sowie `COMMIT` im Setup gemeinsam aktualisieren.
