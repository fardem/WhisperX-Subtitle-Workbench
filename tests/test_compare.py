"""Transcript comparison: word error rate, verdicts, suggestions, HTML report."""

import pytest

import wt_compare as cmp
from helpers import write_srt

REF = "Das ist ein Test mit WhisperX Modell large"


@pytest.fixture
def files(tmp_path):
    a = write_srt(tmp_path / "a.srt", [(0, 5, "Das ist ein Test mit Whisper Modell large")])
    b = write_srt(tmp_path / "b.srt", [(0, 5, "Das ist ein Tesd mit Wisper Modell large")])
    r = write_srt(tmp_path / "r.srt", [(0, 5, REF)])
    return a, b, r


def test_word_error_rate(files):
    rep = cmp.compare(*files)
    assert rep.err["a"].words == 8
    assert rep.wer_a == pytest.approx(1 / 8)
    assert rep.wer_b == pytest.approx(2 / 8)


def test_suggested_replacements(files):
    rep = cmp.compare(*files)
    pairs = {(wrong, right) for wrong, right, _, _ in rep.suggestions}
    assert pairs == {("Tesd", "Test"), ("Whisper", "WhisperX"), ("Wisper", "WhisperX")}


def test_shared_error_found(tmp_path):
    a = write_srt(tmp_path / "a.srt", [(0, 3, "Hallo Welt von Wisper")])
    b = write_srt(tmp_path / "b.srt", [(0, 3, "Hallo Welt von Wisper")])
    r = write_srt(tmp_path / "r.srt", [(0, 3, "Hallo Welt von Whisper")])
    rep = cmp.compare(a, b, r)
    assert len(rep.shared) == 1
    assert rep.wer_a == rep.wer_b == pytest.approx(1 / 4)


def test_case_and_punctuation_are_no_errors(tmp_path):
    a = write_srt(tmp_path / "a.srt", [(0, 3, "hallo, Welt")])
    r = write_srt(tmp_path / "r.srt", [(0, 3, "Hallo Welt.")])
    rep = cmp.compare(a, path_ref=r)
    assert rep.wer_a == 0
    assert len(rep.format_diffs) == 2


def test_turkish_dotted_i(tmp_path):
    # İ/I ↔ i/ı must compare correctly: "İSTANBUL" and "istanbul" are the same word
    a = write_srt(tmp_path / "a.srt", [(0, 3, "İSTANBUL ışık")])
    r = write_srt(tmp_path / "r.srt", [(0, 3, "istanbul IŞIK")])
    assert cmp.compare(a, path_ref=r).wer_a == 0


def test_needs_two_files(tmp_path):
    a = write_srt(tmp_path / "a.srt", [(0, 3, "Hallo")])
    with pytest.raises(ValueError):
        cmp.compare(a)


def test_html_report(files, tmp_path):
    rep = cmp.compare(*files)
    out = cmp.write_report(rep, tmp_path / "report.html")
    html = out.read_text(encoding="utf-8")
    assert html.startswith("<!doctype html>")
    assert "WhisperX" in html and "Tesd" in html
    from wt_version import VERSION
    assert VERSION in html


def test_summary_line(files):
    assert "12.5" in cmp.summary(cmp.compare(*files))


# ─── start timecode, verdicts, audio, names ───────────────────────────────────

WORDS = ("Heute reden wir über die Lage im Land und was jetzt zu tun ist damit alle Menschen wieder sicher "
         "leben arbeiten lernen und feiern können ohne Angst vor morgen").split()


def cues(words, start=0.0, step=1.0):
    return [(start + i * step, start + i * step + 0.9, w) for i, w in enumerate(words)]


@pytest.mark.parametrize("shift", [15, 600, 3600, -30])
@pytest.mark.parametrize("part", [slice(None), slice(8, 20)])
def test_shifted_reference(tmp_path, shift, part):
    a = write_srt(tmp_path / "a.srt", cues(WORDS, 40))
    r = write_srt(tmp_path / "r.srt", cues(WORDS, 40 + shift)[part])
    rep = cmp.compare(a, path_ref=r)
    assert rep.wer_a == 0 and rep.ref_offset == pytest.approx(shift, abs=0.1)
    assert cmp.fmt_time(abs(shift)) in cmp.write_report(rep, tmp_path / "r.html").read_text(encoding="utf-8")


@pytest.mark.parametrize("shift", [0, 3600])
def test_reference_of_the_last_chorus(tmp_path, shift):
    chorus = "wir singen heute alle zusammen dieses alte lied noch einmal"
    verses = [(20 * n, 20 * n + 6, " ".join(f"v{n}{c}" for c in "abcdefghijkl")) for n in range(1, 9) if n not in (1, 4, 7)]
    sung = [(20 * n, 20 * n + 6, chorus.replace("alte", "kalte") if n == 7 else chorus) for n in (1, 4, 7)]
    a = write_srt(tmp_path / "a.srt", sorted(verses + sung))
    r = write_srt(tmp_path / "r.srt", [(140 + shift, 146 + shift, chorus)])
    rep = cmp.compare(a, path_ref=r)
    if not shift:
        assert rep.ref_offset == 0 and rep.wer_a == pytest.approx(0.1)
    else:
        assert rep.ref_offset > 3000


def test_unshifted_reference_keeps_its_times(tmp_path):
    a = write_srt(tmp_path / "a.srt", cues(WORDS))
    rep = cmp.compare(a, path_ref=write_srt(tmp_path / "r.srt", cues(WORDS, 2)))
    assert rep.ref_offset == 0 and rep.timing["a"].median == pytest.approx(-2)


def test_b_is_right_although_the_word_before_is_wrong_in_both(tmp_path):
    a = write_srt(tmp_path / "a.srt", [(0, 5, "das ist der roten Wagen von nebenan")])
    b = write_srt(tmp_path / "b.srt", [(0, 5, "das ist der roten Hagen von nebenan")])
    r = write_srt(tmp_path / "r.srt", [(0, 5, "das ist der blauen Hagen von nebenan")])
    assert [g.verdict for g in cmp.compare(a, b, r).groups] == ["b"]


def test_one_turkish_letter_does_not_make_a_text_turkish(tmp_path):
    text = "Ihr wisst was Erdoğan im Rat gesagt hat und wir wissen es auch In der Tat ist es so wie immer hier"
    a = write_srt(tmp_path / "a.srt", [(0, 9, text)])
    r = write_srt(tmp_path / "r.srt", [(0, 9, text.replace("Ihr", "ihr").replace(" In ", " in "))])
    assert cmp.compare(a, path_ref=r).wer_a == 0


def test_copy_field_leaves_out_words_that_are_right_elsewhere(tmp_path):
    pad = "und dann kam noch jemand aus Berlin dazu"
    a = write_srt(tmp_path / "a.srt", cues(f"eine Mann {pad} eine Hund {pad} eine Frau {pad} Wisper {pad} Wisper".split()))
    r = write_srt(tmp_path / "r.srt", cues(f"einen Mann {pad} einen Hund {pad} eine Frau {pad} Whisper {pad} Whisper".split()))
    page = cmp.write_report(cmp.compare(a, path_ref=r), tmp_path / "r.html").read_text(encoding="utf-8")
    field = page.split('<textarea id="sgtext" readonly>')[1].split("</textarea>")[0]
    assert field == "Wisper = Whisper"


def fake_ffmpeg(monkeypatch, code=0):
    calls = []

    def run(cmd, **_):
        calls.append(cmd)
        cmp.Path(cmd[-1]).write_bytes(b"audio")
        return type("R", (), {"returncode": code})()
    monkeypatch.setattr(cmp.subprocess, "run", run)
    return calls


def test_audio_track_is_named_after_the_media_file_and_reused(tmp_path, monkeypatch):
    calls = fake_ffmpeg(monkeypatch)
    media = tmp_path / "Rede.mp4"
    media.write_bytes(b"1")
    out = cmp.make_audio_preview(media, tmp_path)
    assert out.name.startswith("Rede.mp4") and cmp.make_audio_preview(media, tmp_path) == out and len(calls) == 1
    other = tmp_path / "other" / "Rede.mp4"
    other.parent.mkdir()
    other.write_bytes(b"2")
    cmp.os.utime(other, (1000, 1000))
    cmp.make_audio_preview(other, tmp_path)
    assert len(calls) == 2


def test_failed_audio_track_leaves_no_file(tmp_path, monkeypatch):
    fake_ffmpeg(monkeypatch, code=1)
    media = tmp_path / "Rede.mp4"
    media.write_bytes(b"1")
    assert cmp.make_audio_preview(media, tmp_path) is None
    assert [p.name for p in tmp_path.iterdir()] == ["Rede.mp4"]


def test_long_names_are_shortened(tmp_path):
    stem = "Eine sehr lange Rede vom Kongress " * 4
    a, b = (cmp.report_name(tmp_path / f"{stem}.{x}.srt", tmp_path / f"{stem}.{y}.srt").name
            for x, y in (("small", "large-v3"), ("small", "turbo")))
    assert len(a) < 160 and a != b and "small vs large-v3" in a
    long = "2026-03-14 Konferenz fuer Untertitelung und Barrierefreiheit - Saal 2 Teil {} {}.srt"
    one, two = (cmp.report_name(long.format(n, "large"), long.format(n, "large-v3-turbo")) for n in (1, 2))
    assert one != two
    assert cmp.report_name("Rede.a.srt", "Rede.b.srt").name.startswith("Rede.a vs Rede.b")


def test_command_line_output_is_utf8(files, tmp_path):
    import os, subprocess, sys
    from helpers import ROOT
    r = subprocess.run([sys.executable, str(ROOT / "wt_compare.py"), "--lang", "en", *map(str, files[:2])],
                       capture_output=True, env=dict(os.environ, PYTHONIOENCODING="cp1252"))
    assert r.returncode == 0 and "A↔B" in r.stdout.decode("utf-8")
