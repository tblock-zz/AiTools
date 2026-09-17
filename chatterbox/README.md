# German Voice Output Generator

Dieses Skript ermöglicht die Generierung von hochwertiger deutscher Sprachausgabe aus Text oder Textdateien unter Verwendung von `Chatterbox Multilingual TTS`. Es unterstützt Voice Cloning durch eine bereitgestellte Referenz-WAV-Datei. 

*Note: `run.sh` ist zur Installation/Start unter Linux und `run.ps1` unter Windows 11 gedacht.*

## Funktionen

- **Text-to-Speech (TTS):** Konvertiert direkten Text oder Textdateien in Sprache.
- **Voice Cloning:** Verwendet eine Referenzdatei (`.wav`), um die Stimme für die Ausgabe zu bestimmen.
- **Interaktive Pegelanzeige:** Bietet während der Mikrofonaufnahme ein visuelles Echtzeit-Feedback der Lautstärke (RMS-basiert).
- **Automatisches Chunking:** Teilt lange Texte intelligent in kleinere Abschnitte (basierend auf Silbenanzahl) auf, um die Verarbeitungsqualität zu optimieren und Speicherprobleme zu vermeiden.
- **GPU-Beschleunigung:** Nutzt CUDA für eine schnelle Audiogenerierung.
- **Audio-Merging:** Kombiniert generierte Fragmente nahtlos zu einer finalen `audioOutput.wav`.

## Voraussetzungen

Es gibt je ein Start-/Installationsskript pro Plattform, welche die virtuelle Umgebung `.venv` bei Bedarf erstellen, die Abhängigkeiten installieren und das Hauptskript ausführen:

| Plattform | Skript | Requirements |
| :--- | :--- | :--- |
| **Windows 11** (x86_64) | `run.ps1` | `requirements.txt` (NV CUDA 12.1 getestet) |
| **Linux** (z. B. Ubuntu, NVIDIA DGX Spark) | `run.sh` | `requirementsLinux.txt` (NV CUDA 12.8 / aarch64) |

- **Erster Lauf:** `.venv` wird erstellt und alle Abhängigkeiten installiert. Danach: *Führe das Skript erneut aus*, um den Start einzuleiten.
- **Spätere Läufe:** Die vorhandene Umgebung wird verwendet und `generateGermanVoiceOutput.py` direkt ausgeführt.

### Windows 11

**Voraussetzungen**
- Python **3.10 oder 3.11** (3.12/3.13 funktionieren nicht, weil `numpy==1.25.2` unter Windows nur bis cp311 gebaut ist)
- NVIDIA-Treiber mit CUDA 12.1-Support für die GPU-Beschleunigung
- Für die Mikrofonaufnahme (`--record`): `keyboard` benötigt Administratorrechte
- `git` muss im PATH verfügbar sein (weil `chatterbox` direkt aus dem GitHub-Repository installiert wird)

**Starten (PowerShell)**
```powershell
# 1. Lauf: installiert venv und Abhängigkeiten
.\run.ps1
# 2. Lauf: führt das Skript aus
.\run.ps1 -t "Hallo, dies ist ein Test." -w meineStimme.wav
```

> Hinweis: Je nach PowerShell-Security-Policy muss die Ausführung von Skripten erlaubt sein (`Set-ExecutionPolicy` bzw. `bypass`):
> `powershell -ExecutionPolicy Bypass -File .\run.ps1 -t "Hallo"`.
> Wenn der Administratorrechte-Hinweis beim `--record`-Modus stört, einfach die PowerShell als Administrator starten.

### Linux

Bevor die Installation läuft, werden folgende System-Pakete benötigt (einmalig):

```bash
sudo apt update && sudo apt install -y python3-dev portaudio19-dev libsndfile1
```

```bash
# 1. Lauf: installiert venv und Abhängigkeiten
./run.sh
# 2. Lauf: führt das Skript aus
./run.sh -t "Hallo, dies ist ein Test der Sprachausgabe." -w meineStimme.wav
```

Eine funktionierende CUDA-Umgebung für die GPU-Beschleunigung wird empfohlen.

### Manuelle Einrichtung (beide Plattformen)

```bash
# Windows
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install --upgrade pip
pip install -r requirements.txt          # oder requirementsLinux.txt
python generateGermanVoiceOutput.py -t "Hallo" -w meineStimme.wav
```

```bash
# Linux
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirementsLinux.txt
python generateGermanVoiceOutput.py -t "Hallo" -w meineStimme.wav
```

## Verwendung

Das Skript wird über die Kommandozeile gesteuert.

### Parameter

| Parameter | Beschreibung |
| :--- | :--- |
| `-t`, `--text` | Direkter Text, der vorgelesen werden soll (in Anführungszeichen). |
| `-f`, `--file` | Pfad zu einer Textdatei, deren Inhalt konvertiert werden soll. |
| `-w`, `--wav` | (Optional) Pfad zur Referenz-WAV-Datei für die Stimme. Standard: `recordedSample.wav`. |
| `-r`, `--record` | (Optional) Startet die Mikrofonaufnahme zur Erstellung einer Sprachvorlage. |

### Mikrofonaufnahme (`--record`)

Bei Verwendung des `--record` Parameters startet das Programm im Aufnahmemodus:
1. Halten Sie die **SHIFT-Taste** gedrückt, um die Aufnahme zu starten.
2. Während der Aufnahme erscheint eine **dynamische Pegelanzeige** in der Konsole. Diese visualisiert die aktuelle Lautstärke (RMS), die unter Verwendung von `numpy` in Echtzeit berechnet wird.
3. Sobald Sie die **SHIFT-Taste** loslassen, wird die Aufnahme beendet und als `recordedSample.wav` gespeichert.

Das flüssige visuelle Feedback sorgt für eine professionelle Kontrolle der Eingabelautstärke und stellt sicher, dass das Mikrofon korrekt konfiguriert ist.

### Beispiele

**Direkter Text:**
```powershell
# Windows
.\run.ps1 -t "Hallo, dies ist ein Test der Sprachausgabe." -w meineStimme.wav
```
```bash
# Linux
./run.sh -t "Hallo, dies ist ein Test der Sprachausgabe." -w meineStimme.wav
```

**Text aus einer Datei:**
```powershell
# Windows
.\run.ps1 -f skript.txt -w Pfad\zu\meiner\audioDatei.wav
```
```bash
# Linux
./run.sh -f skript.txt -w Pfad/zu/meiner/audioDatei.wav
```

**Aufnahme einer neuen Sprachvorlage:**
```powershell
# Windows
.\run.ps1 --record
```
```bash
# Linux
./run.sh --record
```

## Funktionsweise

Das Programm ist in vier Hauptphasen unterteilt, um eine effiziente und qualitativ hochwertige Sprachausgabe zu gewährleisten:

### 1. Textverarbeitung und Chunking
Zuerst wird der Eingabetext (aus der Kommandozeile oder einer Datei) normalisiert. Um Speicherüberläufe zu vermeiden und die Qualität des TTS-Modells optimal zu nutzen, wird der Text in kleinere Abschnitte (Chunks) unterteilt.
- **Silben-Heuristik:** Die Funktion `countSyllables` schätzt die Anzahl der Silben basierend auf Vokalgruppen.
- **Satzbasiertes Splitting:** Der Text wird primär an Satzzeichen (`.`, `:`, `!`, `?`) getrennt und dann zu Chunks von ca. 100 Silben gruppiert.

### 2. Modell-Initialisierung (CUDA/GPU)
Das Skript nutzt das `ChatterboxMultilingualTTS` Modell. Es ist standardmäßig auf die Nutzung von **CUDA** ausgelegt, um die Generierung durch GPU-Beschleunigung massiv zu beschleunigen.

### 3. TTS-Generierung (Voice Cloning)
Für jeden Text-Chunk generiert das Modell eine Audio-Sequenz. Dabei dient eine externe WAV-Datei (entweder eine vorhandene oder eine frisch mit `--record` aufgenommene) als "Audio Prompt". Das Modell extrahiert die Charakteristika dieser Stimme und wendet sie auf den generierten Text an.

### 4. Merging und Speicherung
Die einzelnen Audio-Fragmente (Tensors) werden mittels `torch.cat` nahtlos aneinandergefügt. Das finale Ergebnis wird mit `soundfile` (`sf.write`) als `audioGenerated.wav` gespeichert.

## Architektur-Ablauf

```mermaid
graph TD
    A[Text-Input / Datei] --> B[Satz-Splitting]
    B --> C[Silbenbasiertes Chunking]
    C --> D[Chatterbox TTS Generierung]
    E[Referenz WAV / Aufnahme] --> D
    D --> F[Audio Merging via Torch]
    F --> G[audioGenerated.wav]
```

## Technische Details

- **TTS-Engine:** `Chatterbox Multilingual TTS` (HuggingFace: `ResembleAI/chatterbox-turbo`).
- **Hardware-Nutzung:** Optimiert für NVIDIA GPUs via `torch` und `CUDA`.
- **Audio-Input:** `pyaudio` ermöglicht die direkte Aufnahme vom Mikrofon.
- **Steuerung:** Die `keyboard`-Bibliothek erlaubt eine intuitive Steuerung der Aufnahme (Shift-Taste) auf Windows (dort Administratorrechte nötig). Auf Linux/macOS übernimmt dafür `pynput` die Tasten-Erkennung.
- **Pegelmessung:** `numpy` berechnet den RMS-Wert (Root Mean Square) für die Echtzeit-Pegelanzeige.

## Dateistruktur

- **`generateGermanVoiceOutput.py`**: Das Hauptskript für Aufnahme und Generierung.
- **`run.sh`**: Startskript (nur Linux) – erstellt bei Bedarf `.venv`, installiert `requirementsLinux.txt` und startet das Hauptskript.
- **`run.ps1`**: Startskript (nur Windows 11) – erstellt bei Bedarf `.venv`, installiert `requirements.txt` und startet das Hauptskript.
- **`recordedSample.wav`**: Standard-Zieldatei für Mikrofonaufnahmen.
- **`audioGenerated.wav`**: Das final generierte Sprach-Audio.
- **`test.txt`**: (Optional) Beispielhafte Eingabedatei für längere Texte.
