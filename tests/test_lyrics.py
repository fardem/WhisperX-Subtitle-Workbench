"""Lyrics: song lines or words, and their place on a DaVinci Resolve timeline (trimmed, split, other speed)."""

from pathlib import Path

import pytest

import wt_core as core
import wt_resolve as wr
from helpers import ROOT
from test_resolve import make_job

PLAIN = type("U", (), {"romanize_string": staticmethod(lambda w: w)})()


def engine(logs=None):
    return core.Engine(core.Config(ROOT / "whisper_tool.example.ini"),
                       log=(logs.append if logs is not None else lambda m: None))


# ─── Words and cues ───────────────────────────────────────────────────────────

def test_tokens_keep_the_written_word_and_join_signs_to_a_neighbour():
    tokens = core.lyric_tokens(["Night, three –", "– again you!", "♪ ♪"], PLAIN)
    assert [(t[1], t[2]) for t in tokens] == [("Night,", 0), ("three –", 0), ("– again", 1), ("you!", 1)]
    assert [t[0] for t in tokens] == ["night", "three", "again", "you"]


WORDS = [(1.0, 1.2, "Gece", 0), (1.5, 1.6, "üç", 0), (4.0, 4.3, "yine", 1), (4.5, 4.7, "sen", 1)]


def test_song_lines_take_their_words():
    assert core.lyric_cues(WORDS, False, 10.0, 0.0, 0.05) == [(1.0, 1.6, ["Gece üç"]), (4.0, 4.7, ["yine sen"])]


def test_a_word_stays_until_the_next_word_of_its_line():
    assert core.lyric_cues(WORDS, True, 10.0, 0.0, 0.05) == [
        (1.0, 1.5, ["Gece"]), (1.5, 1.6, ["üç"]), (4.0, 4.5, ["yine"]), (4.5, 4.7, ["sen"])]


def test_hold_extends_the_last_word_of_a_line_up_to_the_gap():
    cues = core.lyric_cues(WORDS, True, 5.0, 3.0, 0.05)
    assert [c[1] for c in cues] == [1.5, pytest.approx(3.95), 4.5, 5.0]


# ─── Clips on the timeline ────────────────────────────────────────────────────

SONG = [(0.5, 0.9, "a", 0), (10.5, 10.9, "b", 0), (59.0, 61.0, "c", 1), (70.0, 70.4, "d", 2)]


@pytest.mark.parametrize("clip, expected", [
    (core.LyricClip(Path("s.wav"), 0.0, 0.0, 268.37), [0.5, 10.5, 59.0, 70.0]),
    (core.LyricClip(Path("s.wav"), 20.0, 10.11, 268.37), [20.39, 68.89, 79.89]),        # 10 s trimmed
    (core.LyricClip(Path("s.wav"), 0.0, 0.0, 60.06), [0.5, 10.5, 59.0]),                # split, part 1
    (core.LyricClip(Path("s.wav"), 100.0, 60.06, 268.37), [109.94]),                   # split, part 2
    (core.LyricClip(Path("s.wav"), 0.0, 0.0, 268.37, speed=1.1), [0.5 / 1.1, 10.5 / 1.1, 59 / 1.1, 70 / 1.1]),
    (core.LyricClip(Path("s.wav"), -10.0, 0.0, 268.37), [0.5, 49.0, 60.0]),           # clip begins before In
])
def test_clip_places_the_words_it_plays(clip, expected):
    assert [w[0] for w in core.clip_words(SONG, clip, 65.0)] == pytest.approx([t for t in expected if t < 65])


def test_word_at_the_cut_ends_with_the_clip():
    (w,) = [w for w in core.clip_words(SONG, core.LyricClip(Path("s.wav"), 0.0, 0.0, 60.06), 600) if w[2] == "c"]
    assert w[1] == pytest.approx(60.06)


def measured_job(tmp_path, clips, in_frame=1080000, out_frame=1124047, mode="lyrics_word"):
    """The timeline of resolve/tools/probe_lyrics.lua: 29.97 fps, start 1080000."""
    return make_job(tmp_path / "job", fps=29.97, fps_text="29.97", start_frame=1080000, in_frame=in_frame,
                    out_frame=out_frame, end_frame=1124048, mode=mode, clips=tuple(clips))


SOURCE = r"D:\Demos\Gece Üç (fable 5.2.1).wav"


def test_measured_clips_give_start_and_speed(tmp_path):
    measured_job(tmp_path, [(1080000, 8043, 0, 268.3681, SOURCE), (1089303, 7740, 10.1101, 268.3681, SOURCE),
                            (1100118, 6243, 60.06, 268.3681, SOURCE), (1107000, 7312, 0, 268.3714366667, SOURCE)])
    job = wr.find_job(tmp_path / "job" / "audio.wav")
    clips = wr.lyric_clips(job)
    assert [round(c[1], 3) for c in clips] == [0.0, 310.41, 671.271, 900.9]
    assert [round(c[4], 4) for c in clips] == [1.0, 1.0, 1.0, 1.1]
    assert clips[0][0] == Path(SOURCE)


def test_clips_outside_in_to_out_are_left_out(tmp_path):
    job = measured_job(tmp_path, [(1080000, 8043, 0, 268.3681, SOURCE), (1089303, 7740, 10.1101, 268.3681, SOURCE)],
                       in_frame=1089000, out_frame=1090000)
    (clip,) = wr.lyric_clips(job)
    assert clip[1] == pytest.approx(303 / (30000 / 1001))


def test_broken_clip_entries_are_skipped(tmp_path):
    (tmp_path / "audio.wav").write_bytes(b"x")
    (tmp_path / "job.txt").write_text("format=whisperx-resolve-job/1\naudio=audio.wav\nfps=25\nstart_frame=0\n"
                                      "clip1=0|x|0|1|a.wav\nclip2=25|50|0|2|C:\\a=b|c.wav\n", encoding="utf-8")
    assert wr.find_job(tmp_path / "audio.wav").clips == ((25, 50, 0.0, 2.0, "C:\\a=b|c.wav"),)


def test_lyrics_mode_of_the_plugin_becomes_options_with_clips(tmp_path):
    wt = pytest.importorskip("whisper_tool")
    app = type("App", (), {"cfg": core.Config(ROOT / "whisper_tool.example.ini")})()
    job = measured_job(tmp_path, [(1089303, 7740, 10.1101, 268.3681, SOURCE)])
    o = wt.App._resolve_options(app, job)
    assert (o.mode, len(o.lyric_clips), o.lyric_length) == ("word", 1, job.duration())
    assert o.lyric_clips[0] == core.LyricClip(Path(SOURCE), *wr.lyric_clips(job)[0][1:])
    assert wt.App._resolve_options(app, measured_job(tmp_path / "b", [], mode="lyrics")).mode == "sentence"


# ─── Engine ───────────────────────────────────────────────────────────────────

def song_engine(monkeypatch, logs):
    eng, aligned = engine(logs), []
    def song_words(media, lyrics_file):
        aligned.append(media.name)
        return SONG, 268.37
    monkeypatch.setattr(eng, "_song_words", song_words)
    return eng, aligned


def test_each_song_is_aligned_once_and_placed_per_clip(tmp_path, monkeypatch):
    song, speech = tmp_path / "Gece Üç.wav", tmp_path / "Interview.wav"
    (tmp_path / "Gece Üç.lyric.txt").write_text("a b\nc\nd", encoding="utf-8")
    eng, aligned = song_engine(monkeypatch, logs := [])
    opts = core.JobOptions(mode="word", lyric_length=200.0, lyric_clips=(
        core.LyricClip(speech, 0.0, 0.0, 100.0),
        core.LyricClip(song, 0.0, 0.0, 60.06),
        core.LyricClip(song, 100.0, 60.06, 268.37, speed=1.1)))
    cues = eng.timeline_lyrics(opts)
    assert aligned == ["Gece Üç.wav"]
    assert [(round(c[0], 2), c[2]) for c in cues] == [(0.5, ["a"]), (10.5, ["b"]), (59.0, ["c"]), (109.04, ["d"])]
    assert any("110 %" in m for m in logs)


def test_no_clip_with_a_lyrics_file_names_the_files(tmp_path, monkeypatch):
    eng, _ = song_engine(monkeypatch, [])
    opts = core.JobOptions(lyric_length=10.0, lyric_clips=(core.LyricClip(tmp_path / "Interview.wav", 0, 0, 9),))
    with pytest.raises(core.ToolError, match=r"\.lyric\.txt.*1 \(Interview\.wav\)"):
        eng.timeline_lyrics(opts)


def test_resolve_lyrics_job_without_clips_is_not_transcribed(tmp_path, monkeypatch):
    job = make_job(tmp_path / "job")
    eng, _ = song_engine(monkeypatch, [])
    with pytest.raises(core.ToolError, match=r"Clips checked: 0 \(-\)"):
        eng.process(job.audio_path, core.JobOptions(lyric_length=600.0, lyric_clips=()))


def test_resolve_job_writes_the_lyrics_srt_next_to_the_audio(tmp_path, monkeypatch):
    (tmp_path / "Song.lyric.txt").write_text("a b", encoding="utf-8")
    job = make_job(tmp_path / "job")
    eng, _ = song_engine(monkeypatch, [])
    opts = core.JobOptions(mode="sentence", lyric_length=600.0,
                           lyric_clips=(core.LyricClip(tmp_path / "Song.wav", 0.0, 0.0, 268.37),))
    info = eng.process(job.audio_path, opts)
    assert (info["kind"], info["output"].name, info["cues"]) == ("lyrics", "audio.lyric.srt", 3)


def test_section_marks_are_no_song_lines(tmp_path):
    f = tmp_path / "s.lyric.txt"
    f.write_text("[Verse 1]\nerste zeile\n\n[Chorus] [x2]\n[oh] zweite\n(oh oh)\n[]\n", encoding="utf-8")
    assert core.load_lyrics(f) == ["erste zeile", "[oh] zweite", "(oh oh)"]


@pytest.mark.parametrize("second, starts", [
    (dict(start=0.0), [0.5, 59.0, 70.0]),                        # the same clip on two tracks
    (dict(start=0.04), [0.5, 59.0, 70.0]),                       # one frame later
    (dict(start=10.3, src_start=10.3), [0.5, 59.0, 70.0]),        # cut inside a line, overlapping
    (dict(start=300.0), [0.5, 59.0, 70.0, 300.5, 359.0, 370.0]),  # the song again
])
@pytest.mark.parametrize("mode", ["sentence", "word"])
def test_a_song_on_two_tracks_counts_once(tmp_path, monkeypatch, second, starts, mode):
    song = tmp_path / "s.wav"
    (tmp_path / "s.lyric.txt").write_text("a b\nc\nd", encoding="utf-8")
    eng, _ = song_engine(monkeypatch, [])
    clip = lambda start, src_start=0.0: core.LyricClip(song, start, src_start, 268.37)
    cues = eng.timeline_lyrics(core.JobOptions(mode=mode, lyric_length=600.0, lyric_clips=(clip(0.0), clip(**second))))
    if mode == "word":
        starts = sorted(starts + [t + 10 for t in starts if t % 100 == 0.5])
    assert [round(c[0], 2) for c in cues] == starts


@pytest.mark.parametrize("order", [1, -1])
def test_a_held_word_ends_with_the_longer_of_two_clips(tmp_path, monkeypatch, order):
    song = tmp_path / "s.wav"
    (tmp_path / "s.lyric.txt").write_text("a", encoding="utf-8")
    eng = core.Engine(core.Config(ROOT / "whisper_tool.example.ini"), log=lambda m: None)
    monkeypatch.setattr(eng, "_song_words", lambda *a: ([(2.0, 8.0, "a", 0)], 268.37))
    clips = (core.LyricClip(song, 0.0, 0.0, 2.5), core.LyricClip(song, 0.0, 0.0, 268.37))[::order]
    cues = eng.timeline_lyrics(core.JobOptions(mode="word", lyric_length=600.0, lyric_clips=clips))
    assert [c[:2] for c in cues] == [(2.0, 8.0)]


@pytest.mark.parametrize("gap, end", [(7.5, 9.0), (8.5, 1.4)])
def test_a_word_ends_before_a_long_gap_between_its_letters(gap, end):
    S = lambda a, b: type("Span", (), {"start": round(a * 50), "end": round(b * 50)})()
    assert core.word_end([S(1, 1.2), S(1.3, 1.4), S(1.4 + gap, 1.5 + gap)], 1 / 50) / 50 == pytest.approx(end, abs=.11)
