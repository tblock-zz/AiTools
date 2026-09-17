#!/usr/bin/env bash
# run.sh — startet generateGermanVoiceOutput.py (nur Linux, z. B. DGX Spark)
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

VENV_DIR=".venv"
REQUIREMENTS="requirementsLinux.txt"
PYTHON_FILE="generateGermanVoiceOutput.py"

# Nur für Linux gedacht
if [ "$(uname -s 2>/dev/null)" != "Linux" ]; then
    echo "Fehler: run.sh ist ausschliesslich für Linux gedacht!" >&2
    exit 1
fi

if [ ! -f "$REQUIREMENTS" ]; then
    echo "Fehler: $REQUIREMENTS wurde nicht gefunden." >&2
    exit 1
fi

MARKER="$VENV_DIR/.deps_installed"

install_deps() {
    echo "Installiere Abhängigkeiten aus $REQUIREMENTS"
    "$VENV_DIR/bin/pip" install --upgrade pip
    "$VENV_DIR/bin/pip" install -r "$REQUIREMENTS"
    # chatterbox-tts 0.1.7 pinnt torch==2.6.0 (keine Blackwell-CUDA-Unterstützung,
    # und kein aarch64-CUDA-Wheel) → bewusst mit --no-deps, torch-Version kommt
    # aus requirementsLinux.txt (2.10.0+cu128)
    "$VENV_DIR/bin/pip" install --no-deps chatterbox-tts==0.1.7
    touch "$MARKER"
    echo "Abhängigkeiten wurden installiert."
}

if [ ! -d "$VENV_DIR" ]; then
    echo "Erstelle virtuelle Umgebung: $VENV_DIR"
    python3 -m venv "$VENV_DIR"
fi

# Abhängigkeiten installieren, falls noch nicht geschehen (z. B. leeres/defektes venv)
if [ ! -f "$MARKER" ]; then
    install_deps
    exit 0
fi

if [ ! -f "$PYTHON_FILE" ]; then
    echo "Fehler: $PYTHON_FILE wurde nicht gefunden." >&2
    exit 1
fi

echo "Aktiviere virtuelle Umgebung und starte $PYTHON_FILE"
"$VENV_DIR/bin/python" "$PYTHON_FILE" "$@"
