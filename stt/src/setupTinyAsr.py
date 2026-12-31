"""Richtet TinyASR in stt/tinyasr ein: Bibliothek, Spracherkennung und Sprachpakete.

  python setupTinyAsr.py [--build] de en fr    (ohne Sprachen: de en)

Unter Windows (x64) wird die fertige DLL aus stt/bin benutzt. Sonst, oder mit --build, wird die
Bibliothek aus dem Quellcode gebaut. Dafür sind git und Rust (cargo, https://rustup.rs) nötig,
unter Windows zusätzlich die Visual Studio C++ Build Tools.
"""
import gzip
import shutil
import subprocess
import sys
import sysconfig
import tempfile
import urllib.request
from pathlib import Path
from tinyAsrEngine import LIB_NAME, LID_NAME, TINYASR_DIR, VAD_NAME, findPack
#-------------------------------------------------------------------------------
REPO = "https://github.com/dkaraush/tinyasr.git"
COMMIT = "c2e03f26442ab2e4b9e14c3919a85eede2f86d84"  # geprüfter Stand, API-Version 10
MODEL_URL = f"https://raw.githubusercontent.com/dkaraush/tinyasr/{COMMIT}/models"
PREBUILT_DIR = Path(__file__).resolve().parent.parent / "bin" / "windows-x64"
PACKS = [name + ".tzf" for name in (
  "am ar be bg-sr-hr-bs-sl-mk bn el en-es-it-pt en-fa en-km en-ru-uk fa fr-de gu-bn-pa-si-or-as he hi-mr-ur "
  "hu-fi-et id-ms ja ka-hy kk-ky ko ku lt-lv mn my nl-sv-no-da-is-af pl-cs-sk ro-sq ta-te-kn-ml tg th-lo tk "
  "tr-az tt-ba uz vi yue zh").split()]
#-------------------------------------------------------------------------------
def buildLibrary():
  for tool in ("git", "cargo"):
    if not shutil.which(tool):
      sys.exit(f"'{tool}' wurde nicht gefunden. Bitte installieren (Rust: https://rustup.rs).")

  with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
    def run(*command):
      subprocess.run(command, cwd=tmp, check=True)

    run("git", "init", "-q")
    run("git", "remote", "add", "origin", REPO)
    run("git", "sparse-checkout", "set", "src", "include")  # ohne die über 1 GB großen Modelle
    run("git", "fetch", "-q", "--depth", "1", "--filter=blob:none", "origin", COMMIT)
    run("git", "checkout", "-q", "FETCH_HEAD")
    run("cargo", "rustc", "--release", "--lib", "--features", "c-api",
        "--crate-type", "cdylib", "--target-dir", "target")
    shutil.copy(Path(tmp, "target", "release", LIB_NAME), TINYASR_DIR / LIB_NAME)
    shutil.copy(Path(tmp, "LICENSE"), TINYASR_DIR / "LICENSE")
#-------------------------------------------------------------------------------
def download(name):
  print(f"Lade {name} ...", flush=True)
  part = TINYASR_DIR / (name + ".part")  # erst nach vollständigem Download umbenennen
  with urllib.request.urlopen(f"{MODEL_URL}/{name}.gz", timeout=60) as response, \
       gzip.open(response) as source, open(part, "wb") as target:
    shutil.copyfileobj(source, target)
  part.replace(TINYASR_DIR / name)
#-------------------------------------------------------------------------------
def main(args):
  languages = [arg for arg in args if arg != "--build"] or ["de", "en"]
  packs = {language: findPack(language, PACKS) for language in languages}
  unknown = [language for language, pack in packs.items() if not pack]
  if unknown:
    sys.exit(f"Kein Sprachpaket für: {', '.join(unknown)}. Vorhanden: {', '.join(PACKS)}")

  TINYASR_DIR.mkdir(exist_ok=True)
  if sysconfig.get_platform() == "win-amd64" and "--build" not in args:
    for name in (LIB_NAME, "LICENSE"):
      shutil.copy(PREBUILT_DIR / name, TINYASR_DIR / name)
  else:
    buildLibrary()
  for name in (VAD_NAME, LID_NAME, *sorted(set(packs.values()))):
    download(name)
  print(f"TinyASR ist eingerichtet ({', '.join(languages)}): {TINYASR_DIR}")
#-------------------------------------------------------------------------------
if __name__ == "__main__":
  try:
    main(sys.argv[1:])
  except subprocess.CalledProcessError as e:
    sys.exit(f"Fehlgeschlagen: {' '.join(e.cmd)}")
  except OSError as e:
    sys.exit(f"Fehlgeschlagen: {e}")
