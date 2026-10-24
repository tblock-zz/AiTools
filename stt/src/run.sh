#!/usr/bin/env bash
set -euo pipefail

cuda=false
if [[ $# -gt 1 ]]; then
    printf 'Usage: bash %s [-cuda]\n' "$0" >&2
    exit 2
fi
case "${1:-}" in
    -cuda) cuda=true ;;
    '') ;;
    *)
        printf 'Usage: bash %s [-cuda]\n' "$0" >&2
        exit 2
        ;;
esac

script_dir="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
repository_root="$(dirname -- "$script_dir")"
venv="$repository_root/.venv"
python="$venv/bin/python"
installation_pending="$venv/.stt-installing"

install_system_dependencies() {
    if ! command -v apt-get >/dev/null || ! command -v dpkg-query >/dev/null; then
        printf 'Automatic system package installation requires Debian/Ubuntu (apt-get).\n'
        printf 'On other distributions, install Python 3.11+, venv support, Python headers, build tools, PortAudio and ALSA development libraries manually.\n'
        return
    fi

    local package
    local -a missing=()
    for package in python3 python3-venv python3-dev build-essential libportaudio2 portaudio19-dev libasound2-dev; do
        if [[ "$(dpkg-query -W -f='${Status}' "$package" 2>/dev/null || true)" != 'install ok installed' ]]; then
            missing+=("$package")
        fi
    done
    if [[ ${#missing[@]} -eq 0 ]]; then
        return
    fi

    printf 'Missing system packages: %s\n' "${missing[*]}"
    local answer
    if ! read -r -p 'Install these packages using apt-get? [y/N] ' answer; then
        printf 'System package installation requires confirmation. Rerun in an interactive terminal.\n' >&2
        exit 1
    fi
    case "$answer" in
        y|Y|yes|Yes|j|J|ja|Ja) ;;
        *)
            printf 'Setup cancelled; no system packages were installed.\n' >&2
            exit 1
            ;;
    esac

    local -a elevation=()
    if [[ $EUID -ne 0 ]]; then
        if ! command -v sudo >/dev/null; then
            printf 'sudo is required to install system packages. Ask an administrator to install them, then rerun without sudo.\n' >&2
            exit 1
        fi
        elevation=(sudo)
    fi

    "${elevation[@]}" apt-get update
    "${elevation[@]}" apt-get install -y "${missing[@]}"
}

if [[ ! -x "$python" || -f "$installation_pending" ]]; then
    install_system_dependencies
    if [[ ! -x "$python" ]]; then
        printf 'Creating virtual environment (Python 3.11+ required)...\n'
        python3 -c "import sys; sys.exit(0 if sys.version_info >= (3, 11) else 'Python 3.11 or newer is required.')"
        mkdir -p -- "$venv"
        touch -- "$installation_pending"
        python3 -m venv "$venv"
    fi

    touch -- "$installation_pending"
    "$python" -m pip install --upgrade pip

    torch_index='https://download.pytorch.org/whl/cpu'
    if [[ "$cuda" == true ]]; then
        torch_index='https://download.pytorch.org/whl/cu128'
    fi

    "$python" -m pip install 'torch==2.10.0' --index-url "$torch_index"
    "$python" -m pip install -r "$repository_root/requirements.txt"
    rm -- "$installation_pending"
fi

cd -- "$script_dir"
exec "$python" "$script_dir/speechToText.py"