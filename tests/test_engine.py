"""Engine: cancel, full graphics memory, downloads, lyrics in passes, writing the files."""

import contextlib
import dataclasses
import errno
import os
import subprocess
import sys
import types
import weakref
from pathlib import Path

import numpy as np
import pytest

import wt_core as core
from helpers import ROOT, make_result


def engine():
    return core.Engine(core.Config(ROOT / "whisper_tool.example.ini"), log=lambda m: None)


def test_cancel_takes_effect_in_the_progress_callback():
    eng, seen = engine(), []
    eng.progress = lambda stage, pct: seen.append((stage, pct))
    report = eng._step("asr")
    report(10.0)
    eng.cancel.set()
    with pytest.raises(core.Cancelled):
        report(20.0)
    assert seen == [("asr", 10.0)]


def oom():
    raise RuntimeError("CUDA out of memory. Tried to allocate 12.00 GiB")


def test_out_of_memory_twice_runs_the_fallback():
    eng, unloads = engine(), []
    eng.unload = lambda keep=(): unloads.append(keep)
    assert eng._oom_retry(oom, keep=("mms",), fallback=lambda: "passes") == "passes"
    assert unloads == [("mms",), ("mms",)]


def test_out_of_memory_without_fallback_raises_after_one_retry():
    eng, calls = engine(), []
    eng.unload = lambda keep=(): None
    def fn():
        calls.append(1)
        oom()
    with pytest.raises(core.ToolError, match="batch"):
        eng._oom_retry(fn, keep=())
    assert len(calls) == 2


def test_other_errors_and_cancel_are_not_retried():
    eng, calls = engine(), []
    def fn():
        calls.append(1)
        raise core.Cancelled()
    with pytest.raises(core.Cancelled):
        eng._oom_retry(fn, keep=(), fallback=lambda: "passes")
    assert calls == [1]


def conv_frames(x):
    """Frames of a model without attention: window of 400 samples, hop of 320, like the conv stack of MMS_FA."""
    n = max((len(x) - 400) // core.MMS_HOP + 1, 0)
    cs = np.concatenate([[0.0], np.cumsum(x, dtype=np.float64)])
    k = np.arange(n) * core.MMS_HOP
    return cs[k + 400] - cs[k]


@pytest.mark.parametrize("extra", [-1, 0, 50, 100, 79 + core.LYRICS_CHUNK * core.SAMPLE_RATE, 12345])
def test_passes_give_the_frames_of_one_pass(extra):
    n = 2 * core.LYRICS_CHUNK * core.SAMPLE_RATE + extra
    x = np.random.default_rng(1).random(n)
    passes = [conv_frames(x[lo:hi])[first:end] for lo, hi, first, end in core.emission_chunks(n)]
    assert np.allclose(np.concatenate(passes), conv_frames(x))


class Tensor(np.ndarray):
    def unsqueeze(self, dim):
        return np.expand_dims(self, dim).view(Tensor)

    def to(self, device):
        return self


def lyrics_engine(monkeypatch, seen):
    fake_torch = type(sys)("torch")
    fake_torch.from_numpy = lambda a: a.view(Tensor)
    fake_torch.inference_mode = contextlib.nullcontext
    fake_torch.cat = lambda parts, dim: np.concatenate(parts, axis=dim)
    monkeypatch.setitem(sys.modules, "torch", fake_torch)
    model = lambda wav: (conv_frames(np.asarray(wav[0]))[None, :, None], None)
    def aligner(emission, tokens):
        seen.append(np.asarray(emission))
        return [[Span(10 * i, 10 * i + 5)] for i in range(len(tokens))]
    eng = engine()
    eng._device, eng._uroman = "cpu", type("U", (), {"romanize_string": staticmethod(lambda w: w)})()
    eng._mms = (model, lambda words: words, aligner)
    return eng


class Span:
    def __init__(self, start, end):
        self.start, self.end = start, end


def test_lyrics_in_passes_give_the_cues_of_one_pass(monkeypatch):
    seen = []
    eng = lyrics_engine(monkeypatch, seen)
    audio = np.random.default_rng(2).random(3 * core.LYRICS_CHUNK * core.SAMPLE_RATE + 999).astype(np.float32)
    lines = ["one two", "three"]
    assert eng.align_lyrics(audio, lines, chunked=True) == eng.align_lyrics(audio, lines)
    assert seen[0].shape == seen[1].shape and np.allclose(seen[0], seen[1])


def test_convolutions_in_sections_give_the_frames_of_one_go():
    n = 2 * core.LYRICS_CHUNK * core.SAMPLE_RATE + 12345
    x = np.random.default_rng(1).random((1, n))
    checks, sizes = [], []
    def extract(wave, length):
        sizes.append(wave.shape[1])
        return conv_frames(wave[0])[None, :, None], None
    fake = type(sys)("torch"); fake.cat = lambda parts, dim: np.concatenate(parts, axis=dim)
    import unittest.mock as m
    with m.patch.dict(sys.modules, torch=fake):
        out, _ = core.in_sections(extract, lambda: checks.append(1))(x, None)
    assert np.allclose(out[0, :, 0], conv_frames(x[0]))
    assert len(checks) == 3 and max(sizes) <= 34 * core.SAMPLE_RATE


@pytest.mark.parametrize("device, secs, passes", [("cuda", 1200, False), ("cuda", 1201, True), ("cpu", 1201, False)])
def test_only_a_very_long_recording_is_aligned_in_passes(monkeypatch, tmp_path, device, secs, passes):
    eng, seen = engine(), []
    eng._device = device
    (tmp_path / "s.lyric.txt").write_text("a", encoding="utf-8")
    monkeypatch.setattr(core, "load_audio", lambda *a: np.zeros(secs * core.SAMPLE_RATE, np.float32))
    eng.align_lyrics = lambda audio, lines, chunked=False: (seen.append(chunked), ([], []))[1]
    eng._song_words(tmp_path / "s.wav", tmp_path / "s.lyric.txt")
    assert seen == [passes]


def test_a_very_long_recording_is_tried_again_with_free_memory(monkeypatch, tmp_path):
    eng, tries = engine(), []
    eng._device, eng.unload = "cuda", lambda keep=(): tries.append(keep)
    (tmp_path / "s.lyric.txt").write_text("a", encoding="utf-8")
    monkeypatch.setattr(core, "load_audio", lambda *a: np.zeros((core.LYRICS_WHOLE + 1) * core.SAMPLE_RATE, np.float32))
    eng.align_lyrics = lambda audio, lines, chunked: ([], []) if tries else oom()
    eng._song_words(tmp_path / "s.wav", tmp_path / "s.lyric.txt")
    assert tries == [("mms",)]


# ─── Models: language detection, full memory, downloads ───────────────────────

class Whisper:
    """Answers like a WhisperX pipeline; the first `oom` calls run out of memory."""
    def __init__(self, calls, lang="de", oom=0):
        self.calls, self.lang, self.oom = calls, lang, oom
        self.options = dataclasses.make_dataclass("Options", ["initial_prompt"])(None)

    def detect_language(self, audio):
        return self.lang

    def transcribe(self, audio, batch_size=None, **kw):
        self.calls.append(batch_size)
        if self.oom:
            self.oom -= 1
            raise RuntimeError("CUDA failed with error out of memory")
        return {"segments": [{"start": 0, "end": 1, "text": "Hallo Welt."}]}


@pytest.fixture
def whisperx(monkeypatch):
    fake, alignment = types.ModuleType("whisperx"), types.ModuleType("whisperx.alignment")
    fake.align = lambda *a, **kw: make_result("Hallo Welt.")
    fake.load_align_model = lambda **kw: ("model", "metadata")
    alignment.DEFAULT_ALIGN_MODELS_TORCH, alignment.DEFAULT_ALIGN_MODELS_HF = {"de": "x"}, {"tr": "y"}
    fake.alignment = alignment
    monkeypatch.setitem(sys.modules, "whisperx", fake)
    monkeypatch.setitem(sys.modules, "whisperx.alignment", alignment)
    return fake


def loaded(model=None):
    eng = engine()
    eng._device = "cpu"
    eng._align = {"de": ("model", "metadata")}
    if model:
        eng._whisper, eng._wname, eng._wcompute = model, eng.cfg.model, eng.cfg.compute_type
    return eng


GERMAN, SILENCE = core.JobOptions(language="de"), np.zeros(core.SAMPLE_RATE, np.float32)


def test_the_default_model_detects_the_language(whisperx, monkeypatch):
    eng, asked = loaded(), []
    eng._whisper, eng._wname, eng._wcompute = Whisper([], "lb"), "own", "float16"      # of the file before
    monkeypatch.setattr(core.Engine, "whisper", lambda self, name, compute=None: asked.append(name) or Whisper([]))
    result, _ = eng.transcribe(SILENCE, core.JobOptions())
    assert asked[0] == eng.cfg.model and result["language"] == "de"


def test_full_memory_runs_half_the_batch_at_last(whisperx):
    calls = []
    eng = loaded(Whisper(calls, oom=2))
    run = lambda batch=0: eng.transcribe(SILENCE, GERMAN, batch)
    eng._oom_retry(run, ("whisper",), fallback=lambda: run(4))
    assert calls == [eng.cfg.batch_size, eng.cfg.batch_size, 4]


def test_full_memory_for_the_word_times_repeats_only_that_step(whisperx):
    calls, whisper_loaded = [], []
    model = Whisper(calls)
    eng, ref = loaded(model), weakref.ref(model)
    del model

    def align(*a, **kw):
        whisper_loaded.append(ref() is not None)
        if ref():
            raise RuntimeError("CUDA out of memory")
        return make_result("Hallo Welt.")
    whisperx.align = align
    result, _ = eng.transcribe(SILENCE, GERMAN)
    assert whisper_loaded == [True, False] and len(calls) == 1 and result["model"] == eng.cfg.model


def test_full_memory_for_the_align_model_repeats_only_that_step(whisperx):
    calls, whisper_loaded = [], []
    model = Whisper(calls)
    eng, ref = loaded(model), weakref.ref(model)
    eng._align = {}
    del model

    def load(**kw):
        whisper_loaded.append(ref() is not None)
        if ref():
            raise RuntimeError("CUDA out of memory")
        return "model", {}
    whisperx.load_align_model, whisperx.align = load, lambda *a, **kw: make_result("Hallo Welt.")
    eng.transcribe(SILENCE, GERMAN)
    assert whisper_loaded == [True, False] and len(calls) == 1


@pytest.mark.parametrize("error, on_disk, message", [
    ("CUDA failed with error out of memory", True, "Graphics memory"),
    ("ConnectionError", False, "could not be downloaded")])
def test_first_use_of_a_model_names_the_real_error(whisperx, monkeypatch, error, on_disk, message):
    monkeypatch.setitem(sys.modules, "whisperx.asr", types.ModuleType("whisperx.asr"))
    eng, disk, tries = loaded(), [False], []
    monkeypatch.setattr(core, "model_on_disk", lambda name: disk[0])

    def load(*a, **kw):
        tries.append(1)
        disk[0] = on_disk
        raise RuntimeError(error)
    whisperx.load_model = load
    with pytest.raises(core.ToolError, match=message):
        eng._oom_retry(lambda: eng.whisper("large-v3"), keep=("whisper",))
    assert len(tries) == (2 if on_disk else 1)


def test_a_word_ends_with_its_last_letter_and_not_after_the_silence(whisperx):
    result = make_result("Hallo.")
    word = result["segments"][0]["words"][0]
    word.update(start=0.0, end=7.0)
    result["segments"][0]["chars"] = [{"char": c, "start": 0.1 * i, "end": 0.1 * i} for i, c in enumerate("Hallo")]
    whisperx.align = lambda *a, **kw: result
    aligned, _ = loaded(Whisper([])).transcribe(SILENCE, GERMAN)
    assert aligned["segments"][0]["words"][0]["end"] < 1


def test_a_failed_download_is_an_error_and_is_tried_again(whisperx):
    eng, tries = loaded(), []
    eng._align = {}

    def load(**kw):
        tries.append(kw)
        raise ValueError("could not be found in huggingface")
    whisperx.load_align_model = load
    for _ in range(2):
        with pytest.raises(core.ToolError):
            eng.align_model("tr")
    assert len(tries) == 2 and eng.align_model("gu") is None       # no model for Gujarati: not an error


@pytest.mark.parametrize("stderr, message", [
    ("[out#0/s16le @ 0x55] Output file does not contain any stream\nError opening output files: Invalid argument",
     "No audio"),
    ("[Parsed_x @ 0x1] No option name near '1'\nError opening output files: Invalid argument",
     "ffmpeg: No option name near '1'")])
def test_ffmpeg_errors_name_the_cause(monkeypatch, stderr, message):
    monkeypatch.setattr(core.subprocess, "run", lambda *a, **kw: types.SimpleNamespace(
        returncode=1, stderr=stderr.encode(), stdout=b""))
    with pytest.raises(core.ToolError, match=message):
        core.load_audio("x", "ffmpeg")


@pytest.mark.parametrize("own, value", [("", "0"), ("1", "1")])
def test_pyannote_sends_no_usage_data_unless_set(own, value):
    env = {k: v for k, v in os.environ.items() if k != "PYANNOTE_METRICS_ENABLED"}
    code = "import whisper_tool, os; print(os.environ['PYANNOTE_METRICS_ENABLED'])"
    r = subprocess.run([sys.executable, "-c", code], cwd=ROOT, capture_output=True, text=True,
                       env={**env, **({"PYANNOTE_METRICS_ENABLED": own} if own else {})})
    assert r.stdout.strip() == value, r.stderr


# ─── Writing the files ────────────────────────────────────────────────────────

@pytest.fixture
def job(tmp_path, monkeypatch):
    """→ run(result, **[Output] values): one file in media/, its folder and the log; the Workbench is in tool/."""
    media, tool = tmp_path / "media", tmp_path / "tool"
    media.mkdir()
    tool.mkdir()
    (media / "a.wav").touch()
    monkeypatch.setattr(core, "load_audio", lambda *a: np.zeros(10 * core.SAMPLE_RATE, np.float32))
    monkeypatch.setattr(core, "__file__", str(tool / "wt_core.py"))

    def run(result=None, **output):
        ini = tmp_path / "x.ini"
        values = "".join(f"{k} = {v}\n" for k, v in output.items())
        ini.write_text(f"[Gaps]\nenabled = 1\n[Output]\n{values}", encoding="utf-8")
        eng = core.Engine(core.Config(ini), log=run.log.append)
        found = {**(result or make_result("Ağaç ist grün.")), "model": "m"}
        eng.transcribe = lambda *a: (found, eng.cfg.rules("de"))
        return eng.process(media / "a.wav", core.JobOptions(keep_json=True))
    run.log, run.media, run.tool = [], media, tool
    return run


def refuse(monkeypatch, folder, *functions):
    def wrap(real):
        def f(a, *rest, **kw):
            if any(str(x).startswith(str(folder)) for x in (a, *rest) if isinstance(x, (str, Path))):
                raise PermissionError(13, "Permission denied")
            return real(a, *rest, **kw)
        return f
    for owner, name in functions:
        monkeypatch.setattr(owner, name, wrap(getattr(owner, name)))


def test_characters_missing_in_the_encoding_give_utf8(job):
    (job.media / "a.srt").write_text("old", encoding="utf-8")
    job(encoding="cp1252")
    assert "Ağaç" in (job.media / "a.srt").read_text("utf-8")
    assert sum(".bak" in line for line in job.log) == 1


def test_a_backup_name_fits_into_a_windows_path(tmp_path, monkeypatch):
    srt = tmp_path / ("a" * 60 + ".srt")
    srt.write_text("old", encoding="utf-8")
    monkeypatch.setattr(core, "MAX_PATH", len(str(srt)) + 5)
    bak = core.keep_changed(srt, ["new"])
    assert len(str(bak)) == core.MAX_PATH and bak.suffix == ".bak" and bak.read_text("utf-8") == "old"


@pytest.mark.parametrize("error, written", [(errno.ENOENT, "new"), (errno.ENOSPC, "old")])
def test_without_a_temporary_file_the_target_is_written_unless_the_disk_is_full(tmp_path, monkeypatch, error, written):
    srt, real = tmp_path / "a.srt", Path.write_bytes
    srt.write_text("old", encoding="utf-8")

    def write_bytes(self, data):
        if self.suffix == ".tmp":
            raise OSError(error, "refused")
        return real(self, data)
    monkeypatch.setattr(Path, "write_bytes", write_bytes)
    with contextlib.nullcontext() if written == "new" else pytest.raises(OSError):
        core.write_whole(srt, b"new")
    assert srt.read_text("utf-8") == written


def test_no_text_is_an_error_and_keeps_the_srt(job, monkeypatch):
    (job.media / "a.srt").write_text("old", encoding="utf-8")
    monkeypatch.setattr(core, "find_gaps", lambda *a: [(5.0, 7.0, -3.0)])
    with pytest.raises(core.ToolError):
        job({"segments": [], "language": "de"})
    assert (job.media / "a.srt").read_text("utf-8") == "old" and (job.media / "a.gaps.srt").exists()


def test_a_gap_list_that_cannot_be_written_does_not_stop_the_run(job, monkeypatch):
    monkeypatch.setattr(core, "find_gaps", lambda *a: [(5.0, 7.0, -3.0)])
    (job.media / "a.gaps.srt").mkdir()
    job()
    assert (job.media / "a.srt").exists() and any("a.gaps.srt" in line for line in job.log)


def test_an_open_srt_is_overwritten_directly(job, monkeypatch):
    refuse(monkeypatch, job.media, (os, "replace"))
    assert job()["output"] == job.media / "a.srt"
    assert sorted(p.name for p in job.media.iterdir()) == ["a.json", "a.srt", "a.wav"]


def test_a_folder_that_refuses_moves_the_files_to_the_workbench(job, monkeypatch):
    refuse(monkeypatch, job.media, (os, "replace"), (Path, "write_bytes"))
    (job.tool / "a.srt").write_text("of another recording", encoding="utf-8")
    assert job()["output"] == job.tool / "a.srt" and "Ağaç" in (job.tool / "a.srt").read_text("utf-8")
    assert (job.tool / "a.json").exists() and [p.name for p in job.media.iterdir()] == ["a.wav"]
    kept = list(job.tool.glob("a.srt.*.bak"))
    assert len(kept) == 1 and kept[0].read_text("utf-8") == "of another recording"
    assert any(str(job.tool / "a.srt") in line and str(job.media / "a.srt") in line for line in job.log)
