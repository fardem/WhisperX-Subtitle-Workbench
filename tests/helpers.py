"""Test helpers: hand-made WhisperX results and SRT files."""

import time
from pathlib import Path

import pytest

import wt_core

ROOT = Path(__file__).resolve().parent.parent


def make_result(text: str, start: float = 0.0, step: float = 0.4, length: float = 0.3,
                pauses: dict | None = None, language: str = "de") -> dict:
    """
    WhisperX-like result with one segment and word timestamps.
    Every word lasts `length` s, the next one starts `step` s later.
    pauses = {word_index: extra_seconds} inserts a pause before that word.
    """
    words, t = [], start
    for i, w in enumerate(text.split()):
        t += (pauses or {}).get(i, 0.0)
        words.append({"word": w, "start": round(t, 3), "end": round(t + length, 3)})
        t += step
    end = words[-1]["end"] if words else start
    return {"segments": [{"start": start, "end": end, "text": text, "words": words}], "language": language}


def write_srt(path: Path, cues) -> Path:
    """cues = [(start, end, text)] → SRT file."""
    wt_core.write_srt(path, [(s, e, [t]) for s, e, t in cues])
    return path


def open_window(make):
    """make() with a new Tk; on Windows reading init.tcl fails now and then, so it is tried again."""
    from tkinter import TclError
    for attempt in range(5):
        try:
            return make()
        except TclError as e:
            if "display" in str(e):
                pytest.skip(f"no display: {e}")
            if attempt == 4:
                raise
            time.sleep(0.2)
