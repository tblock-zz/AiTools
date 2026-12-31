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
- [x] `src/setupTinyAsr.py`: baut den festgelegten Commit und legt alles in `tinyasr/` ab (von Git ignoriert)
- [x] README ergänzt, Anleitung in `INSTALL_TINYASR.md`

## Was geprüft ist

| Punkt | Stand |
|---|---|
| Setup unter Linux x86_64 | läuft |
| TinyASR über `processAudio` mit einer echten deutschen Aufnahme (2,8 s) | Text richtig |
| Stille, falsche Sprache, unbekannte `ENGINE` | verhält sich richtig |
| Whisper: Gerätewahl und Audioformat | nur mit Attrappen geprüft |
| Windows, echtes Mikrofon, echte Tastatureingabe | **nicht geprüft** |

## Offen

### Zuerst
- [ ] Klären, ob lokal eine neuere, nicht gepushte `speechToText.py` existiert. Die README beschrieb schon vor
      diesem Branch automatische GPU-Wahl, Audio im Speicher und `turbo`, der Code auf GitHub aber nicht.
- [ ] `INSTALL_TINYASR.md` unter Windows 11 durchspielen, vor allem den Bau von `tinyasr.dll`.
- [ ] Mit echtem Mikrofon diktieren, mit beiden Engines.
- [ ] Whisper mit echtem Modell testen, einmal mit CUDA und einmal auf der CPU.
- [ ] Danach Branch in `master` übernehmen und `git switch claude/stt-tinyasr` aus `INSTALL_TINYASR.md` entfernen.

### Danach
- [ ] README und Code angleichen: Die README nennt `turbo` als eingestelltes Modell, im Code steht `large-v3`.
- [ ] Sprachbefehl angleichen: Die README nennt „neue Zeile“, der Code reagiert nur auf „Kommando neue Zeile“.
- [ ] Unbenutztes `COMPUTE_TYPE` in `speechToText.py` entfernen.
- [ ] Englische Fachbegriffe in deutschen Sätzen testen (das Modell `fr-de` enthält kein Englisch). Bei Bedarf
      `tinyasr_file_set_context` anbinden, um eigene Begriffe zu bevorzugen.

### Ideen (nicht beauftragt, vorher abstimmen)
- [ ] TinyASR auch in `assistent` anbieten. Dort läuft Whisper `base` (21,5 % Fehlerrate laut Hersteller).
- [ ] Fertige Bibliotheken bereitstellen, damit niemand Rust installieren muss.
- [ ] PyTorch und Whisper nicht installieren, wenn nur TinyASR genutzt wird.

## Hinweise für die Weiterarbeit

- **Dateiformat:** Die Python-, Markdown- und PowerShell-Dateien nutzen CRLF, `run.sh` muss LF behalten.
  `requirements.txt` ist UTF-16. Einrückung in Python: 2 Leerzeichen, Namen in camelCase.
- **TinyASR aktualisieren:** `COMMIT` in `setupTinyAsr.py` ändern. Ändert sich dabei die API-Version, die Signaturen
  mit `include/tinyasr.h` abgleichen und `API_VERSION` in `tinyAsrEngine.py` anpassen.
- **Sprache:** TinyASR erkennt genau eine Sprache pro Lauf und braucht 16 kHz, mono, float32 in [-1, 1].
- **Schnelltest ohne Mikrofon** (in `src`, Pfad zu Python je nach System):
  `../.venv/bin/python -c "from tinyAsrEngine import TinyAsrEngine; TinyAsrEngine(); print('OK')"`

## Quellen

- TinyASR: <https://github.com/dkaraush/tinyasr> (Apache 2.0)
- Benchmark des Herstellers: <https://dkaraush.github.io/tinyasr/benchmark.html>
