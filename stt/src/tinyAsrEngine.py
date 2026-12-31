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
MODEL_NAME = "fr-de.tzf"
VAD_NAME = "silero_vad.onnx"
API_VERSION = 10
ERR_LEN = 512
#-------------------------------------------------------------------------------
class TinyAsrEngine:
  #---------------------------------------------------------------------------
  def __init__(self, language="de", threads=None):
    paths = [TINYASR_DIR / name for name in (LIB_NAME, MODEL_NAME, VAD_NAME)]
    missing = [p.name for p in paths if not p.is_file()]
    if missing:
      raise FileNotFoundError(
        f"TinyASR ist nicht eingerichtet, es fehlt: {', '.join(missing)}. "
        "Bitte zuerst src/setupTinyAsr.py ausführen.")
    self.language = language.encode()
    self.lib = self._loadLibrary(paths[0])
    err = ctypes.create_string_buffer(ERR_LEN)
    self.models = self.lib.tinyasr_load_file(os.fsencode(paths[1]), os.fsencode(paths[2]), err, ERR_LEN)
    if not self.models:
      raise RuntimeError(f"TinyASR-Modell nicht ladbar: {err.value.decode(errors='replace')}")
    self.lib.tinyasr_set_threads(self.models, threads or min(4, os.cpu_count() or 1))
    self.transcribe(np.zeros(0, dtype=np.float32))  # ungültige Sprache sofort melden
  #---------------------------------------------------------------------------
  @staticmethod
  def _loadLibrary(path):
    lib = ctypes.CDLL(str(path))
    ptr, text, size, u32 = ctypes.c_void_p, ctypes.c_char_p, ctypes.c_size_t, ctypes.c_uint32
    signatures = {
      "tinyasr_version": (u32, []),
      "tinyasr_load_file": (ptr, [text, text, text, size]),
      "tinyasr_set_threads": (None, [ptr, u32]),
      "tinyasr_file_new": (ptr, [ptr, text, u32, text, size]),
      "tinyasr_file_push": (None, [ptr, ctypes.POINTER(ctypes.c_float), size]),
      "tinyasr_file_finish": (None, [ptr]),
      "tinyasr_file_next": (text, [ptr]),
      "tinyasr_file_free": (None, [ptr]),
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
    err = ctypes.create_string_buffer(ERR_LEN)
    job = self.lib.tinyasr_file_new(self.models, self.language, 0, err, ERR_LEN)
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
