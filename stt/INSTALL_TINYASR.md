# TinyASR installieren: Schritt für Schritt

Diese Anleitung richtet das Diktier-Tool mit TinyASR ein, also der Spracherkennung, die nur die CPU braucht.
Für Whisper ist nichts davon nötig, dafür reicht die [README](README.md).

> **Stand:** Der Bau von TinyASR wurde unter Linux getestet. Das Tool selbst lief mit Windows-Python und einer
> Windows-DLL unter Wine. Die Installationsschritte sind unter echtem Windows noch nicht getestet.

Du brauchst: Internetzugang und einige GB freien Speicherplatz (die C++ Build Tools und PyTorch sind groß).

## Windows 11

Alle Befehle in **PowerShell** eingeben.

### 1. Python und Git installieren

Zuerst prüfen, was schon da ist:

```powershell
python --version
git --version
```

Python muss 3.11 oder neuer sein. Was fehlt, so installieren:

```powershell
winget install --id Python.Python.3.13 -e
winget install --id Git.Git -e
```

### 2. Visual Studio C++ Build Tools installieren

Rust braucht unter Windows den Linker von Microsoft:

```powershell
winget install --id Microsoft.VisualStudio.2022.BuildTools -e --override "--wait --passive --add Microsoft.VisualStudio.Workload.VCTools --includeRecommended"
```

Alternativ von Hand: <https://visualstudio.microsoft.com/visual-cpp-build-tools/> herunterladen und im
Installer **„Desktopentwicklung mit C++“** ankreuzen.

### 3. Rust installieren

```powershell
winget install --id Rustlang.Rustup -e
```

Alternativ `rustup-init.exe` von <https://rustup.rs> starten und die Vorgaben bestätigen.

**Danach PowerShell schließen und neu öffnen**, sonst wird `cargo` nicht gefunden. Dann prüfen:

```powershell
rustup default stable
cargo --version
```

Nötig ist Version 1.87 oder neuer. Ist sie älter: `rustup update stable`.

### 4. Projekt holen

```powershell
git clone https://github.com/tblock-zz/AiTools.git
cd AiTools
git switch claude/stt-tinyasr
cd stt
```

Der `git switch` entfällt, sobald der Branch in `master` übernommen ist.
Hast du das Projekt schon, reichen `git fetch` und `git switch claude/stt-tinyasr`.

### 5. TinyASR auswählen

In `src\speechToText.py` oben ändern:

```python
ENGINE = "tinyasr"
```

Das vor dem ersten Start tun, sonst lädt das Programm erst das mehrere GB große Whisper-Modell.

### 6. Python-Pakete installieren

```powershell
.\src\run.ps1
```

Das Skript legt `.venv` an, installiert die Pakete und startet dann das Programm. Beim ersten Mal endet es mit
**„TinyASR ist nicht eingerichtet“**. Das ist an dieser Stelle richtig. Gibt es `.venv` schon, entfällt der Schritt.

Blockiert PowerShell das Skript, vorher `Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned` eingeben.

### 7. TinyASR bauen

```powershell
.venv\Scripts\python src\setupTinyAsr.py
```

Am Ende steht „TinyASR ist eingerichtet“. Im Ordner `tinyasr` liegen dann `tinyasr.dll`,
`fr-de.tzf` (Deutsch), `en-ru-uk.tzf` (Englisch), `tinylid.bin` (Spracherkennung) und `silero_vad.onnx`.

### 8. Prüfen und starten

```powershell
cd src
..\.venv\Scripts\python -c "from tinyAsrEngine import TinyAsrEngine; TinyAsrEngine(); print('OK')"
cd ..
.\src\run.ps1
```

Erscheint `OK` und danach „Bereit.“, ist alles eingerichtet: **Strg links + Alt links + Strg rechts** halten,
sprechen, loslassen.

## Sprachen einstellen

In `src/speechToText.py`:

```python
TINYASR_LANGUAGES = ["de", "en"]
```

- **Mehrere Sprachen:** `tinylid` erkennt bei jeder Aufnahme die Sprache, danach wird das passende Paket benutzt.
  Die erste Sprache ist die Hauptsprache und gilt, wenn die Erkennung unsicher ist.
- **Eine Sprache:** `["de"]` schaltet die Erkennung ab.
- **Weitere Sprachen:** zuerst alle Pakete holen, z. B. `.venv\Scripts\python src\setupTinyAsr.py de en fr`,
  dann die Liste ergänzen.

Pro Aufnahme gilt eine Sprache. Einzelne englische Wörter in einem deutschen Satz soll das deutsche Paket laut
Hersteller übernehmen.

## Linux (Debian/Ubuntu)

```bash
# 1. Systempakete
sudo apt-get update
sudo apt-get install -y git curl python3 python3-venv python3-dev build-essential libportaudio2 portaudio19-dev libasound2-dev
python3 --version        # 3.11 oder neuer

# 2. Rust (Vorgaben bestätigen)
curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs | sh
. "$HOME/.cargo/env"
cargo --version          # 1.87 oder neuer

# 3. Projekt
git clone https://github.com/tblock-zz/AiTools.git
cd AiTools
git switch claude/stt-tinyasr
cd stt
```

4. In `src/speechToText.py` `ENGINE = "tinyasr"` setzen.
5. `bash ./src/run.sh` ausführen. Es installiert die Pakete und endet beim ersten Mal mit „TinyASR ist nicht eingerichtet“.
6. TinyASR bauen, prüfen und starten:

```bash
.venv/bin/python src/setupTinyAsr.py
(cd src && ../.venv/bin/python -c "from tinyAsrEngine import TinyAsrEngine; TinyAsrEngine(); print('OK')")
bash ./src/run.sh
```

Unter Wayland können globale Tastenkürzel eingeschränkt sein.

## Wenn etwas nicht klappt

| Meldung | Lösung |
|---|---|
| `'cargo' wurde nicht gefunden` | Terminal neu öffnen. Hilft das nicht, Rust erneut installieren (Schritt 3). |
| `'git' wurde nicht gefunden` | Git installieren und Terminal neu öffnen. |
| `linker 'link.exe' not found` | Die C++ Build Tools fehlen (Schritt 2). |
| `edition2024 is required` oder ähnlich | Rust ist zu alt: `rustup update stable`. |
| `TinyASR ist nicht eingerichtet` | `setupTinyAsr.py` ausführen (Schritt 7). |
| `TinyASR-Version … statt 10` | `setupTinyAsr.py` erneut ausführen. |
| `es fehlt: Sprachpaket für …` | `setupTinyAsr.py` mit allen gewünschten Sprachen ausführen, siehe „Sprachen einstellen“. |
| Falsche Sprache erkannt | Nur die Sprachen eintragen, die du wirklich sprichst, oder nur eine: `["de"]`. |
| `Fehler im Mikrofon-Thread` | Mikrofon anschließen. Unter Windows: Einstellungen > Datenschutz und Sicherheit > Mikrofon, Zugriff für Desktop-Apps erlauben. |

**Zurück zu Whisper:** `ENGINE = "whisper"` setzen. Rust und die C++ Build Tools werden nur zum Bauen gebraucht und
können danach wieder deinstalliert werden.
