# TODO: TinyASR in `stt`

Übergabe für einen Menschen oder Agenten, der hier weitermacht. Stand: 31.12.2026, Branch `claude/stt-tinyasr`.

## Ziel

TinyASR als zusätzliche Engine für Rechner ohne NVIDIA-GPU. **Whisper bleibt der Standard**, weil `large-v3`
genauer ist (Wortfehlerrate Deutsch, FLEURS, Herstellerangabe: 3,9 % gegenüber 7,7 %).

## Erledigt

- [x] Schalter `ENGINE` und Funktion `loadEngine()` in `src/speechToText.py`
- [x] `DEVICE = "auto"` wählt CUDA oder CPU (vorher fest `cuda`)
- [x] Audio geht als float32 im Speicher an die Engine, ohne temporäre WAV-Datei
- [x] `src/tinyAsrEngine.py`: ctypes-Anbindung an die C-Schnittstelle von TinyASR
- [x] `src/setupTinyAsr.py`: nimmt unter Windows die fertige DLL aus `bin/`, baut sonst den festgelegten Commit, lädt die
      Modelle und legt alles in `tinyasr/` ab (von Git ignoriert)
- [x] Fertige `tinyasr.dll` in `bin/windows-x64/`, Herkunft und Bauanleitung in `bin/README.md`
- [x] Automatische Spracherkennung mit `tinylid`, Voreinstellung `TINYASR_LANGUAGES = ["de", "en"]`
- [x] README ergänzt, Anleitung in `INSTALL_TINYASR.md`

## Was geprüft ist

| Punkt | Stand |
|---|---|
| Setup unter Linux x86_64 | läuft |
| TinyASR über `processAudio` mit einer echten deutschen Aufnahme (2,8 s) | Text richtig |
| Spracherkennung de/en mit 1 deutschen und 4 englischen Aufnahmen (3 bis 17 s) | alle richtig |
| Stille, falsche Sprache, unbekannte `ENGINE` | verhält sich richtig |
| Whisper: Gerätewahl und Audioformat | nur mit Attrappen geprüft |
| Wine 9 mit Windows-Python 3.13: Setup, fertige DLL, Spracherkennung, Hotkey, Tippen | läuft (Aufnahmen statt Mikrofon) |
| Echtes Windows: Installation, Mikrofon, `setupTinyAsr.py --build` | **nicht geprüft** |

## Offen

### Zuerst
- [ ] Klären, ob lokal eine neuere, nicht gepushte `speechToText.py` existiert. Die README beschrieb schon vor
      diesem Branch automatische GPU-Wahl, Audio im Speicher und `turbo`, der Code auf GitHub aber nicht.
- [ ] `INSTALL_TINYASR.md` unter Windows 11 durchspielen.
- [ ] Mit echtem Mikrofon diktieren, mit beiden Engines. Testsätze:
      1. „Können wir das Treffen bitte auf Donnerstag um halb drei verschieben?“
      2. „Bitte erstelle einen neuen Branch und öffne danach einen Pull Request.“ (englische Begriffe)
      3. „Please send me the report by Friday afternoon.“ (Spracherkennung)
      4. „Ja, genau.“ (sehr kurze Aufnahme)
      5. „Erste Zeile Kommando neue Zeile zweite Zeile“ (Zeilenumbruch)
- [ ] Whisper mit echtem Modell testen, einmal mit CUDA und einmal auf der CPU.
- [ ] Danach Branch in `master` übernehmen und `git switch claude/stt-tinyasr` aus `INSTALL_TINYASR.md` entfernen.

### Danach
- [ ] README und Code angleichen: Die README nennt `turbo` als eingestelltes Modell, im Code steht `large-v3`.
- [ ] Sprachbefehl angleichen: Die README nennt „neue Zeile“, der Code reagiert nur auf „Kommando neue Zeile“.
- [ ] `MIN_PROBABILITY` (0.5) in `tinyAsrEngine.py` mit eigenen Aufnahmen prüfen. Bei englischen Ausschnitten unter
      etwa 2 s war `tinylid` oft unsicher, dann wird die Hauptsprache benutzt.
- [ ] Unbenutztes `COMPUTE_TYPE` in `speechToText.py` entfernen.
- [ ] Englische Fachbegriffe in deutschen Sätzen testen (laut Hersteller bleiben einzelne
      englische Wörter im Paket `fr-de` erhalten). Bei Bedarf
      `tinyasr_file_set_context` anbinden, um eigene Begriffe zu bevorzugen.

### Ideen (nicht beauftragt, vorher abstimmen)
- [ ] TinyASR auch in `assistent` anbieten. Dort läuft Whisper `base` (21,5 % Fehlerrate laut Hersteller).
- [ ] Statt der eigenen Anbindung das Python-Paket
      [aioasr](https://pypi.org/project/aioasr/) nutzen. Es bringt TinyASR fertig für Windows, Linux und macOS mit und
      lädt Modelle selbst. Stand 31.12.2026 ist es wenige Tage alt, Beta und ein Einzelprojekt. Vorher klären: Audio
      direkt aus dem Speicher möglich? Sprachen auf de/en einschränkbar?
- [ ] PyTorch und Whisper nicht installieren, wenn nur TinyASR genutzt wird.

## Hinweise für die Weiterarbeit

- **Dateiformat:** Die Python-, Markdown- und PowerShell-Dateien nutzen CRLF, `run.sh` muss LF behalten.
  `requirements.txt` ist UTF-16. Einrückung in Python: 2 Leerzeichen, Namen in camelCase.
- **TinyASR aktualisieren:** `COMMIT` in `setupTinyAsr.py` ändern und die DLL nach `bin/README.md` neu bauen. Ändert sich dabei die API-Version, die Signaturen
  mit `include/tinyasr.h` abgleichen und `API_VERSION` in `tinyAsrEngine.py` anpassen.
- **Sprache:** TinyASR braucht pro Lauf genau eine Sprache, `tinylid` nennt sie nur. Das Paket wählt `findPack()` anhand
  des Dateinamens (`fr-de.tzf`), alle Pakete werden beim Start geladen.
- **Audio:** TinyASR und `tinylid` brauchen 16 kHz, mono, float32 in [-1, 1].
- **Wine-Test:** `numpy` 2.4.2 stürzt unter Wine 9 ab (`crealf` fehlt), 2.1.0 läuft. Mit US-Tastatur macht
  Wine aus „ö“ ein „o“, weil sein `VkKeyScanW` die falsche Taste meldet.
- **Schnelltest ohne Mikrofon** (in `src`, Pfad zu Python je nach System):
  `../.venv/bin/python -c "from tinyAsrEngine import TinyAsrEngine; TinyAsrEngine(); print('OK')"`

## Quellen

- TinyASR: <https://github.com/dkaraush/tinyasr> (Apache 2.0)
- Benchmark des Herstellers: <https://dkaraush.github.io/tinyasr/benchmark.html>
