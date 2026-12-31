# STT (Speech To Text) / Push To Talk Tool

A lightweight Python tool that listens to your microphone while a hotkey is pressed, transcribes the speech using OpenAI's Whisper model, and types the result directly into your active window.

---

## English

### Installation

#### Prerequisites
   - Python 3.11+ (required by the pinned dependencies; tested with Python 3.11)
   - FFmpeg is not required for microphone recordings; audio is passed directly to Whisper in memory.

#### Setup Environment
   Clone/copy the project to your desired directory and open a terminal in the repository root.

##### Windows 11
###### Automatic Setup and Startup

   Run the PowerShell launcher for CPU setup or to start an existing installation:

   ```powershell
   .\src\run.ps1
   ```

   For an NVIDIA GPU, use this command for the first installation instead:

   ```powershell
   .\src\run.ps1 -cuda
   ```

   - **First launch:** Requires Python 3.11+ available as `python` and internet access. The launcher creates `.venv` in the repository root, upgrades pip, installs PyTorch (CPU by default, CUDA 12.8 with `-cuda`) and `requirements.txt`, then starts `speechToText.py`.
   - **Later launches:** Uses the existing environment without reinstalling packages. No manual activation is needed, and `-cuda` does not change an existing installation.
   - **Interrupted installation:** Stops on installation errors and retries unfinished package installation on the next launch. Use the same `-cuda` option when retrying a GPU setup.
   - **Working directory:** Paths are resolved relative to the launcher, so it can also be called from another directory. From `src`, use `.\run.ps1`.

   If PowerShell blocks the script, you can allow local scripts for the current PowerShell session, subject to your organization's security policy:

   ```powershell
   Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned
   ```

   After the Python program exits, press Enter to close the launcher. Whisper may download the selected model on its first use; wait until the ready message appears before using the hotkey.

###### Manual Setup

   Run these commands from the repository root in PowerShell:

   ```powershell
   python -m venv .venv  
   .venv\Scripts\Activate.ps1
   python -m pip install --upgrade pip
   ```

   Install **one** of the following PyTorch builds before installing the remaining requirements.

   **CPU only** (no NVIDIA GPU required):

   ```powershell
   python -m pip install torch==2.10.0 --index-url https://download.pytorch.org/whl/cpu
   ```

   **NVIDIA GPU / CUDA 12.8** (requires a compatible NVIDIA GPU and driver):

   ```powershell
   nvidia-smi
   python -m pip install torch==2.10.0 --index-url https://download.pytorch.org/whl/cu128
   ```

   The CUDA wheel includes the runtime libraries; a separate CUDA Toolkit installation is normally unnecessary. The CUDA version shown by `nvidia-smi` is the driver's supported CUDA level, not the installed PyTorch build. If switching builds in an existing environment, add `--force-reinstall` to the chosen PyTorch install command and stop the tool first.

   Then install the project requirements and check the environment:

   ```powershell
   python -m pip install -r requirements.txt
   python -m pip check
   python -c "import torch; print('PyTorch:', torch.__version__); print('CUDA available:', torch.cuda.is_available())"
   ```

   For the NVIDIA build, expect a version ending in `+cu128` and `CUDA available: True`. For the CPU build, `False` is expected. Restart the tool after changing packages; it selects CUDA automatically when available and otherwise uses the CPU.

   On GPUs with 6 GB VRAM, start with `MODEL_SIZE = "small"` in `src/speechToText.py`. The configured `"turbo"` model may fit, but leaves less memory headroom; `"large-v3"` generally needs more VRAM.

   *Note: On some systems, you might need to install `portaudio` for `sounddevice` to work.*

##### Requirements Files

   `requirements.txt` is the pinned environment snapshot used by both launchers, including indirect dependencies. Its `torch==2.10.0` pin accepts the CPU or CUDA build installed above, but does not select a CUDA package index on its own. Installing this file alone does not guarantee GPU support. It still includes `scipy`, which the current source no longer uses directly.

   `requirementsLinux.txt` is a separate, hardware-specific CUDA 13 nightly snapshot for the Linux setup below, not a generic CPU requirements file. Its exact nightly versions must be available from the corresponding PyTorch index; installing the latest nightly does not necessarily satisfy those pins.

##### Linux
###### Automatic Setup and Startup

   Use Bash on Linux. On Debian/Ubuntu, the launcher checks system packages during initial or unfinished setup: `python3`, `python3-venv`, `python3-dev`, `build-essential`, `libportaudio2`, `portaudio19-dev` and `libasound2-dev`. If any are missing, it asks for confirmation, runs `apt-get update` and installs only the missing packages. Non-root users need `sudo`; enter its password directly in the terminal if prompted. Run the launcher as your normal user, not with `sudo`, so the virtual environment and model cache remain user-owned.

   Python 3.11+ must be available as `python3` after system package installation. Older distributions may provide an older default Python; install a supported version and its matching venv/development packages separately in that case. Other Linux distributions require manual installation of the equivalent system dependencies; the launcher does not invoke a different package manager automatically.

   Run from the repository root for CPU setup or to start an existing installation:

   ```bash
   bash ./src/run.sh
   ```

   For the first installation with a compatible NVIDIA GPU and driver:

   ```bash
   bash ./src/run.sh -cuda
   ```

   - **First launch:** Checks system dependencies and, after confirmation, installs missing Debian/Ubuntu packages. Then creates `.venv`, upgrades pip, installs PyTorch 2.10.0 (CPU by default, CUDA 12.8 with `-cuda`) and `requirements.txt`, and starts `speechToText.py`. Internet access is required for installation and the first model download.
   - **Later launches:** Uses `.venv/bin/python` directly without activation, system package checks or package installation. `-cuda` does not change an existing installation.
   - **Interrupted installation:** Stops on errors, declined confirmation or unavailable interactive input. Rerun in an interactive terminal to retry unfinished setup; use the same `-cuda` option when retrying a GPU setup.
   - **Working directory:** Paths are relative to the launcher; from `src`, use `bash ./run.sh`. The launcher exits with the Python program, without an extra pause.

   Use a separate checkout/environment for Linux and Windows; their `.venv` directories are not interchangeable. Microphone access and a supported desktop session are required by `sounddevice` and `pynput`; global hotkeys may be restricted under Wayland. This launcher targets Linux Bash, not Windows Git Bash.

###### Specialized CUDA 13 Nightly Setup

   The following manual setup is separate from `run.sh` and uses the hardware-specific `requirementsLinux.txt` snapshot. It is not the default Bash installation path.

   ```bash
   python -m venv .venv  
   source .venv/bin/activate
   sudo apt-get update
   sudo apt-get install libportaudio2 portaudio19-dev libasound2-dev ffmpeg

   ```

I am using an ASUS Ascent DX10, so Blackwell architecture. Therefore I have currently to install the latest CUDA build. But you also can use CPU only build, then it is only a bit slower.

   ```bash
   pip3 uninstall torch torchaudio -y
   pip3 install --pre torch torchvision --index-url https://download.pytorch.org/whl/nightly/cu130

   ```
   ```bash
   pip install -r requirementsLinux.txt
   ```

### Speech Engine: Whisper or TinyASR

   Select the engine at the top of `src/speechToText.py`:

   ```python
   ENGINE = "whisper"   # default; or "tinyasr"
   ```

   - **`whisper`**: Best accuracy, recommended with an NVIDIA GPU. `DEVICE = "auto"` uses CUDA when available and otherwise the CPU.
   - **`tinyasr`**: [TinyASR](https://github.com/dkaraush/tinyasr) runs on the CPU only, with language packs of about 35 MB each. Recommended without a GPU.
   - **Languages**: `TINYASR_LANGUAGES = ["de", "en"]` lists the languages you speak, main language first. With several languages, `tinylid` detects the language of each recording and the matching pack is used; if the result is uncertain, the main language is used. With a single entry, e.g. `["de"]`, detection is off. All listed packs are loaded at startup. Whisper always detects the language itself.

   Step-by-step instructions in German, including Rust: [INSTALL_TINYASR.md](INSTALL_TINYASR.md). Open tasks: [TODO.md](TODO.md).

   TinyASR must be set up once. On Windows x64 a prebuilt library from `bin/` is used. On other systems it is built from source, which requires `git` and [Rust](https://rustup.rs) 1.87+. Run from the repository root:

   ```powershell
   .venv\Scripts\python src\setupTinyAsr.py
   ```
   ```bash
   .venv/bin/python src/setupTinyAsr.py
   ```

   This installs German and English. For other languages, pass all codes, e.g. `setupTinyAsr.py de en fr`, and add them to `TINYASR_LANGUAGES`.

   The library and models are stored in `tinyasr/` (not tracked by git).

### Usage

1. **Start the tool**:
   On Windows, run the PowerShell launcher from the repository root:
   ```powershell
   .\src\run.ps1
   ```
   It installs missing dependencies on first launch as described above. For the first NVIDIA GPU installation, use `-cuda`. Existing installations start directly with the PyTorch build already installed.

   The alternative `src\run_stt.bat` requires an existing `.venv` and must be run from `src`; it does not perform automatic installation.

   On Linux, run the Bash launcher from the repository root:
   ```bash
   bash ./src/run.sh
   ```
   Use `bash ./src/run.sh -cuda` for the first CUDA 12.8 installation. As on Windows, existing environments start without reinstallation.

   To run Python directly, activate your environment first, then execute:
   ```bash
   cd src
   python speechToText.py
   ```
2. **Operation**:
   - Press and hold **LEFT CTRL + LEFT ALT + RIGHT CTRL**.
   - Speak while holding the keys. You will see a level meter in the console.
   - Release the keys to stop recording.
   - The tool will transcribe the audio in the background and "type" it into your current cursor position.
   - Saying **"neue Zeile"** will insert a line break.
3. **Exit**:
   - Press `CTRL+C` in the terminal window.

### Architecture

The tool is built with a multi-threaded approach to ensure responsiveness:

- **Main Thread**: Manages the keyboard listener (`pynput`) and coordinates state.
- **Microphone Thread**: Handles real-time audio streaming from the soundcard using `sounddevice`.
- **Worker Thread**: Triggered on hotkey release; handles the heavy lifting of Whisper transcription in the background so the UI/listener doesn't freeze.
- **UI/Output**: Uses ANSI escape codes for a clean, two-line console interface (Level meter + Transcription).

