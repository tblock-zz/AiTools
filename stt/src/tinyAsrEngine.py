"""Minimale ctypes-Anbindung an TinyASR (https://github.com/dkaraush/tinyasr)."""
import ctypes
import json
import os
import sys
from pathlib import Path
import numpy as np
#-------------------------------------------------------------------------------
TINYASR_DIR = Path(__file__).resolve().parent.parent / "tinyasr"
LIB_NAME = {"win32": "tinyasr.dll", "darwin": "libtinyasr.dylib"}.get(sys.platform, "libtinyasr.so")
VAD_NAME = "silero_vad.onnx"
LID_NAME = "tinylid.bin"
ENGLISH_PACK = "en-ru-uk.tzf"  # "en" steht auch in anderen Paketen, die sind aber nicht für Englisch gedacht
API_VERSION = 10
ERR_LEN = 512
MIN_PROBABILITY = 0.5  # darunter gilt die Erkennung als unsicher und die erste Sprache wird benutzt
#-------------------------------------------------------------------------------
def findPack(language, names):
  """Name des Sprachpakets zu einem Code wie "de" oder "uz-Cyrl" (Paketnamen: "fr-de.tzf"), sonst None"""
  base = language.split("-")[0]
  if base == "en":
    return ENGLISH_PACK if ENGLISH_PACK in names else None
  return next((n for n in sorted(names) if base in n.removesuffix(".tzf").split("-")), None)
#-------------------------------------------------------------------------------
class TinyAsrEngine:
  #---------------------------------------------------------------------------
  def __init__(self, languages=("de",), threads=None):
    """Eine Sprache: fest eingestellt. Mehrere: tinylid erkennt sie pro Aufnahme, die erste ist die Hauptsprache."""
    self.languages = [languages] if isinstance(languages, str) else list(languages)
    if not self.languages:
      raise ValueError("TinyASR braucht mindestens eine Sprache.")
    self.threads = threads or min(4, os.cpu_count() or 1)
    installed = [p.name for p in TINYASR_DIR.glob("*.tzf")]
    packs = {language: findPack(language, installed) for language in self.languages}
    needed = [LIB_NAME, VAD_NAME] + ([LID_NAME] if len(self.languages) > 1 else [])
    missing = [name for name in needed if not (TINYASR_DIR / name).is_file()]
    missing += [f"Sprachpaket für {language}" for language, pack in packs.items() if not pack]
    if missing:
      raise FileNotFoundError(
        f"TinyASR ist nicht eingerichtet, es fehlt: {', '.join(missing)}. "
        f"Bitte zuerst ausführen: src/setupTinyAsr.py {' '.join(self.languages)}")
    self.lib = self._loadLibrary(TINYASR_DIR / LIB_NAME)
    loaded = {pack: self._loadPack(pack) for pack in set(packs.values())}
    self.models = {language: loaded[pack] for language, pack in packs.items()}
    for language in self.languages:  # ungültige Sprachcodes sofort melden
      self._recognize(np.zeros(0, dtype=np.float32), language)
    self.lid = self._loadLid() if len(self.languages) > 1 else None
  #---------------------------------------------------------------------------
  def _loadPack(self, name):
    err = ctypes.create_string_buffer(ERR_LEN)
    models = self.lib.tinyasr_load_file(
      os.fsencode(TINYASR_DIR / name), os.fsencode(TINYASR_DIR / VAD_NAME), err, ERR_LEN)
    if not models:
      raise RuntimeError(f"TinyASR-Modell {name} nicht ladbar: {err.value.decode(errors='replace')}")
    self.lib.tinyasr_set_threads(models, self.threads)
    return models
  #---------------------------------------------------------------------------
  def _loadLid(self):
    data = (TINYASR_DIR / LID_NAME).read_bytes()
    lid = self.lib.tinylid_load(data, len(data))
    if not lid:
      raise RuntimeError(f"{LID_NAME} ist nicht ladbar.")
    vad = (TINYASR_DIR / VAD_NAME).read_bytes()
    if self.lib.tinylid_set_vad(lid, vad, len(vad)) != 0:
      raise RuntimeError(f"{VAD_NAME} ist für tinylid nicht ladbar.")
    self.lib.tinylid_set_threads(lid, self.threads)
    known = {self.lib.tinylid_language(lid, i).decode().split("-")[0]
             for i in range(self.lib.tinylid_num_languages(lid))}
    unknown = [language for language in self.languages if language.split("-")[0] not in known]
    if unknown:
      raise ValueError(f"tinylid kann diese Sprachen nicht erkennen: {', '.join(unknown)}")
    return lid
  #---------------------------------------------------------------------------
  @staticmethod
  def _loadLibrary(path):
    lib = ctypes.CDLL(str(path))
    ptr, text, size, u32 = ctypes.c_void_p, ctypes.c_char_p, ctypes.c_size_t, ctypes.c_uint32
    floats = ctypes.POINTER(ctypes.c_float)
    signatures = {
      "tinyasr_version": (u32, []),
      "tinyasr_load_file": (ptr, [text, text, text, size]),
      "tinyasr_set_threads": (None, [ptr, u32]),
      "tinyasr_file_new": (ptr, [ptr, text, u32, text, size]),
      "tinyasr_file_push": (None, [ptr, floats, size]),
      "tinyasr_file_finish": (None, [ptr]),
      "tinyasr_file_next": (text, [ptr]),
      "tinyasr_file_free": (None, [ptr]),
      "tinylid_load": (ptr, [text, size]),
      "tinylid_set_vad": (ctypes.c_int32, [ptr, text, size]),
      "tinylid_set_threads": (None, [ptr, u32]),
      "tinylid_num_languages": (u32, [ptr]),
      "tinylid_language": (text, [ptr, u32]),
      "tinylid_detect": (ctypes.c_int32, [ptr, floats, size, text, text, size, floats]),
    }
    for name, (restype, argtypes) in signatures.items():
      function = getattr(lib, name)
      function.restype = restype
      function.argtypes = argtypes
    if lib.tinyasr_version() != API_VERSION:
      raise RuntimeError(f"TinyASR-Version {lib.tinyasr_version()} statt {API_VERSION}. "
                         "Bitte src/setupTinyAsr.py erneut ausführen.")
    return lib
  #---------------------------------------------------------------------------
  def transcribe(self, audio):
    """audio: mono, 16 kHz, float32 im Bereich [-1, 1]"""
    audio = np.ascontiguousarray(audio, dtype=np.float32)
    return self._recognize(audio, self.detectLanguage(audio))
  #---------------------------------------------------------------------------
  def detectLanguage(self, audio):
    """Gesprochene Sprache der Aufnahme. Ist sie unsicher oder keine Sprache zu hören: die Hauptsprache"""
    if self.lid is None:
      return self.languages[0]
    code = ctypes.create_string_buffer(32)
    probability = ctypes.c_float()
    result = self.lib.tinylid_detect(
      self.lid, audio.ctypes.data_as(ctypes.POINTER(ctypes.c_float)), len(audio),
      ",".join(self.languages).encode(), code, len(code), ctypes.byref(probability))
    if result < 0:
      raise RuntimeError("tinylid: Spracherkennung fehlgeschlagen.")
    if result == 0 or probability.value < MIN_PROBABILITY:
      return self.languages[0]
    return code.value.decode()
  #---------------------------------------------------------------------------
  def _recognize(self, audio, language):
    err = ctypes.create_string_buffer(ERR_LEN)
    job = self.lib.tinyasr_file_new(self.models[language], language.encode(), 0, err, ERR_LEN)
    if not job:
      raise RuntimeError(f"TinyASR: {err.value.decode(errors='replace')}")
    try:
      self.lib.tinyasr_file_push(job, audio.ctypes.data_as(ctypes.POINTER(ctypes.c_float)), len(audio))
      self.lib.tinyasr_file_finish(job)
      words = []
      while (piece := self.lib.tinyasr_file_next(job)) is not None:
        words += [word["text"] for word in json.loads(piece)]
      return " ".join(words)
    finally:
      self.lib.tinyasr_file_free(job)
