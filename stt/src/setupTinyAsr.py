"""Baut TinyASR aus dem Quellcode und legt Bibliothek und Modelle in stt/tinyasr ab.

Benötigt git und Rust (cargo, https://rustup.rs), unter Windows zusätzlich die
Visual Studio C++ Build Tools. Nur einmal nötig.
"""
import gzip
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from tinyAsrEngine import LIB_NAME, MODEL_NAME, TINYASR_DIR, VAD_NAME
#-------------------------------------------------------------------------------
REPO = "https://github.com/dkaraush/tinyasr.git"
COMMIT = "c2e03f26442ab2e4b9e14c3919a85eede2f86d84"  # geprüfter Stand, API-Version 10
#-------------------------------------------------------------------------------
def main():
  for tool in ("git", "cargo"):
    if not shutil.which(tool):
      sys.exit(f"'{tool}' wurde nicht gefunden. Bitte installieren (Rust: https://rustup.rs).")

  with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
    def run(*command):
      subprocess.run(command, cwd=tmp, check=True)

    run("git", "init", "-q")
    run("git", "fetch", "--depth", "1", REPO, COMMIT)
    run("git", "checkout", "-q", "FETCH_HEAD")
    run("cargo", "rustc", "--release", "--lib", "--features", "c-api",
        "--crate-type", "cdylib", "--target-dir", "target")

    TINYASR_DIR.mkdir(exist_ok=True)
    shutil.copy(Path(tmp, "target", "release", LIB_NAME), TINYASR_DIR / LIB_NAME)
    shutil.copy(Path(tmp, "LICENSE"), TINYASR_DIR / "LICENSE")
    for name in (MODEL_NAME, VAD_NAME):
      with gzip.open(Path(tmp, "models", name + ".gz")) as source, open(TINYASR_DIR / name, "wb") as target:
        shutil.copyfileobj(source, target)
  print(f"TinyASR ist eingerichtet: {TINYASR_DIR}")
#-------------------------------------------------------------------------------
if __name__ == "__main__":
  try:
    main()
  except subprocess.CalledProcessError as e:
    sys.exit(f"Fehlgeschlagen: {' '.join(e.cmd)}")
