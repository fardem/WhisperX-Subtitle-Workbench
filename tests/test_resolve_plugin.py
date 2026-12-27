"""
The Lua plugin against a fake DaVinci Resolve (tests/resolve_mock.lua) that behaves like Resolve Studio 21.1.2,
render settings like 21.2.0.6.
Needs the package "lupa" (pip install lupa), otherwise the tests are skipped. It does not replace a test in Resolve.
"""

import os
from pathlib import Path

import pytest

lupa = pytest.importorskip("lupa")
from lupa import luajit21  # noqa: E402

import wt_i18n as i18n  # noqa: E402
import wt_resolve as wr  # noqa: E402
from helpers import ROOT  # noqa: E402

MOCK_LUA = (Path(__file__).parent / "resolve_mock.lua").read_text(encoding="utf-8")
TEMPLATE = (ROOT / "resolve" / wr.PLUGIN_FILE).read_text(encoding="utf-8")


class Harness:
    def __init__(self, tmp_path: Path, lang="de", template=None):
        self.wb = tmp_path / "Workbench"
        (self.wb / "venv").mkdir(parents=True, exist_ok=True)
        (self.wb / "whisper_tool.py").write_text("# fake", encoding="utf-8")
        self.python = self.wb / "venv" / "pythonw"
        self.python.write_text("", encoding="utf-8")
        self.last = self.wb / wr.TEMP_DIR.name
        self.last.mkdir(parents=True, exist_ok=True)
        self.texts = wr.plugin_texts()
        self.lang = lang
        self.code = template if template is not None else wr.build_plugin(
            TEMPLATE, self.wb, self.python, lang, self.texts, "0.5.0")
        self.lua = luajit21.LuaRuntime(unpack_returned_tuples=True)
        self.log: list[str] = []
        self.commands: list[str] = []
        self.error = None
        g = self.lua.globals()
        as_lua = self.lua.eval("function(f) return function(...) return f(...) end end")
        g.print = lambda *a: self.log.append(" ".join(str(x) for x in a))
        g.os.execute = as_lua(self._execute)        # a real Lua function: the plugin checks type()
        g.PY = self.lua.table_from({
            "read": lambda p: Path(p).read_text(encoding="utf-8") if Path(p).is_file() else None,
            "write": lambda p, t: Path(p).write_text(t, encoding="utf-8") and True,
            "exists": lambda p: Path(p).is_file(),
            "isdir": lambda p: Path(p).is_dir(),
            "mkdir": lambda p: Path(p).mkdir(parents=True, exist_ok=True) or True,
            "rmdir": self._rmdir,
            "sep": os.sep,
            "scenario": self._scenario,
        })
        self.lua.execute(MOCK_LUA)
        self.mock = g.MOCK
        self.steps = None

    def _execute(self, cmd):
        self.commands.append(cmd)
        return 0

    @staticmethod
    def _rmdir(p):
        try:
            Path(p).rmdir()
            return True
        except OSError:
            return False

    def _scenario(self):
        try:
            self.steps(self)
        except BaseException as e:            # re-raised after the plugin returned
            self.error = e

    def run(self, steps, **setup):
        self.mock.setup(_lua_tables(self.lua, setup))
        for key in ("deliver_marks",):
            if key in setup:
                self.mock[key] = _lua_tables(self.lua, setup[key])
        self.steps = steps
        self.lua.execute(self.code)
        if self.error:
            raise self.error

    # helpers used inside the steps
    def T(self, key, **kw):
        i18n.load(self.lang)
        try:
            return i18n.T(f"plugin.{key}", **kw)
        finally:
            i18n.load("en")

    def text(self, item):
        return self.mock.text(item)

    def tick(self, n=1):
        for _ in range(n):
            self.mock.tick()

    def click(self, item):
        self.mock.click(item)

    def calls(self, name):
        return [tuple(c.values())[1:] for c in self.mock.calls.values() if c[1] == name]

    def job_dirs(self):
        return [d for d in self.last.iterdir() if d.is_dir()]

    def tracks(self):
        tl = self.mock.timeline
        out = []
        for t in tl.tracks.values():
            out.append({"name": t.name, "enabled": t.enabled, "locked": t.locked,
                        "starts": [it.start for it in t["items"].values()]})
        return out

    def workbench_hands_over(self, lang="de", cues=((1.0, 2.5, "Hallo"), (4.0, 6.0, "Welt")), **extra):
        """What the Workbench does: transcribe (fake SRT next to the WAV) and hand over."""
        (job_dir,) = self.job_dirs()
        wav = job_dir / "audio.wav"
        job = wr.find_job(wav)
        assert job is not None, "the plugin's job.txt is not recognized"
        srt = job_dir / "audio.srt"
        srt.write_text("".join(f"{i}\n{_t(a)} --> {_t(b)}\n{txt}\n\n" for i, (a, b, txt) in enumerate(cues, 1)),
                       encoding="utf-8")
        (job_dir / "audio.gaps.srt").write_text("1\n00:00:00,000 --> 00:00:01,000\nx\n\n", encoding="utf-8")
        return job, wr.hand_over(job, srt, lang, last_dir=self.last, **extra)


def _t(sec):
    ms = round(sec * 1000)
    return f"{ms // 3600000:02}:{ms // 60000 % 60:02}:{ms // 1000 % 60:02},{ms % 1000:03}"


def _lua_tables(lua, value):
    """Nested dicts/lists → Lua tables (lists become 1-based)."""
    if isinstance(value, dict):
        return lua.table_from({k: _lua_tables(lua, v) for k, v in value.items()})
    if isinstance(value, (list, tuple)):
        return lua.table_from([_lua_tables(lua, v) for v in value])
    return value


def timeline(**kw):
    base = {"name": "Interview Müller", "id": "TL-1", "fps": 25, "start": 90000, "start_tc": "01:00:00:00",
            "last": 90000 + 25 * 600, "tracks": [], "marks": {}}
    base.update(kw)
    return base


# ─── Transcribe → hand over → import ──────────────────────────────────────────

def test_full_round_trip_with_in_out(tmp_path):
    h = Harness(tmp_path)
    marks = {"video": {"in": 250, "out": 1500}, "audio": {"in": 250, "out": 1500}}
    result = {}

    def steps(h):
        assert h.T("ready") == h.text("Status")
        assert "Interview Müller" in h.text("Info")
        h.click("Transcribe")
        assert h.mock.page == "deliver"
        h.tick()                                    # rendering 50 %
        assert "50" in h.text("Status")
        h.tick()                                    # render finished → job.txt, Workbench started
        assert h.mock.page == "edit"                # page restored
        assert len(h.commands) == 1 and "whisper_tool.py" in h.commands[0] and "audio.wav" in h.commands[0]
        assert h.T("hint_changes") in h.text("Status")
        job, res = h.workbench_hands_over()
        result["job"], result["res"] = job, res
        h.tick()                                    # done.txt → import
        result["status"] = h.text("Status")

    h.run(steps, timelines=[timeline(marks=marks)])
    job, res = result["job"], result["res"]
    assert (job.start_frame, job.in_frame, job.out_frame, job.whole) == (90000, 90250, 91500, False)
    assert ("MarkIn,MarkOut,SelectAllFrames",) in h.calls("SetRenderSettingsCall")
    assert ("SelectAllFrames",) not in h.calls("SetRenderSettingsCall")
    assert res.offset == pytest.approx(10.0)       # 250 frames at 25 fps
    tracks = h.tracks()
    assert len(tracks) == 1                         # no subtitle track before → one new track
    assert tracks[0]["name"] == "WhisperX DE" and tracks[0]["enabled"]
    assert tracks[0]["starts"] == [90000 + 11 * 25, 90000 + 14 * 25]   # In point + 1 s and + 4 s
    assert result["status"].startswith(h.T("placed", n=2, track=1, name="WhisperX DE"))
    assert h.job_dirs() == []                       # WAV and job folder deleted
    (name,) = [p.name for p in h.last.iterdir()]
    assert name.startswith("Interview_Mueller_DE_") and name.endswith(".srt")
    assert list(h.mock.renders.values()) == []      # render job deleted
    assert all("WhisperX-Backup" not in p for p in h.mock.presets.values())
    assert (h.mock.format.format, h.mock.format.codec) == ("mov", "H264")   # Deliver settings restored
    assert h.mock.saved == 1                        # project saved before the import
    folders = [f.name for f in h.mock.root.subs.values()]
    assert folders == ["WhisperX"] and h.mock.current_folder.name == "Master"


def test_whole_timeline_and_marks_restored(tmp_path):
    h = Harness(tmp_path)

    def steps(h):
        h.click("Transcribe")
        h.tick(2)
        assert h.mock.timeline.marks.video is None   # the Deliver page had set marks – removed again
        h.workbench_hands_over(cues=((0.4, 1.0, "a"),))
        h.tick()

    h.run(steps, timelines=[timeline(start=0, start_tc="00:00:00:00", last=25 * 60)],
          deliver_marks={"in": 10, "out": 20})
    assert ("SelectAllFrames", True) in h.calls("SetRenderSettings")
    assert not any(c[0] == "MarkIn" for c in h.calls("SetRenderSettings"))
    assert h.tracks()[0]["starts"] == [10]          # 0.4 s × 25 fps


def test_out_mark_on_the_end_frame_renders_up_to_the_last_frame(tmp_path):
    h = Harness(tmp_path)
    result = {}

    def steps(h):
        h.click("Transcribe")
        h.tick(2)
        result["job"], _ = h.workbench_hands_over()

    mark = {"in": 250, "out": 25 * 600}
    h.run(steps, timelines=[timeline(marks={"video": mark, "audio": mark})])
    assert (result["job"].in_frame, result["job"].out_frame) == (90250, 90000 + 25 * 600 - 1)
    assert ("MarkOut", 90000 + 25 * 600 - 1) in h.calls("SetRenderSettings")
    assert (250, 25 * 600 - 1, "audio") in h.calls("SetMarkInOut")
    assert (h.mock.timeline.marks.audio["in"], h.mock.timeline.marks.audio.out) == (250, 25 * 600 - 1)


def test_in_mark_alone_renders_up_to_the_last_frame_and_stays(tmp_path):
    h = Harness(tmp_path)
    result = {}

    def steps(h):
        h.click("Transcribe")
        h.tick(2)
        result["job"], _ = h.workbench_hands_over()

    mark = {"in": 250}
    h.run(steps, timelines=[timeline(marks={"video": mark, "audio": mark})])
    assert (result["job"].in_frame, result["job"].out_frame, result["job"].whole) == (90250, 104999, False)
    assert h.calls("SetMarkInOut") == [] and h.calls("ClearMarkInOut") == []
    assert (h.mock.timeline.marks.audio["in"], h.mock.timeline.marks.audio.out) == (250, None)


def test_render_job_with_another_range_stops_before_rendering(tmp_path):
    h = Harness(tmp_path)
    seen = {}

    def steps(h):
        h.mock.job_range = h.lua.table_from([90000, 104999])
        h.click("Transcribe")
        seen["status"] = h.text("Status")

    h.run(steps, timelines=[timeline(marks={"audio": {"in": 250, "out": 1500}})])
    why = h.T("err_job_range", got="90000-104999", want="90250-91500")
    assert seen["status"] == h.T("render_failed", why=why)
    assert h.calls("StartRendering") == [] and list(h.mock.renders.values()) == []
    assert h.mock.page == "edit" and h.job_dirs() == [] and h.commands == []
    assert (h.mock.format.format, h.mock.format.codec) == ("mov", "H264")


def test_29_97_drop_frame_one_hour_start(tmp_path):
    h = Harness(tmp_path)
    start = 107892                                  # 01:00:00;00 drop frame
    marks = {"audio": {"in": 300, "out": 9000}}
    out = {}

    def steps(h):
        h.click("Transcribe")
        h.tick(2)
        out["job"], out["res"] = h.workbench_hands_over(cues=((1.0, 2.0, "x"),))
        h.tick()

    h.run(steps, timelines=[timeline(fps=29.97, drop="1", start=start, start_tc="01:00:00;00",
                                     last=start + 20000, marks=marks)])
    assert out["res"].offset == pytest.approx(300 * 1001 / 30000, abs=0.0005)
    # SRT time 11.01 s → frame start + round(11.01 × 29.97) = start + 330
    assert h.tracks()[0]["starts"] == [start + 330]
    assert not any("position" in line.lower() and "warn" in line.lower() for line in h.log)


def test_first_empty_track_is_used_and_others_deactivated(tmp_path):
    h = Harness(tmp_path)
    tracks = [{"name": "Original", "enabled": True, "items": [{"start": 10, "stop": 20, "text": "x"}]},
              {"name": "Subtitle 2", "enabled": False}]

    def steps(h):
        h.click("Transcribe")
        h.tick(2)
        h.workbench_hands_over()
        h.tick()

    h.run(steps, timelines=[timeline(tracks=tracks)])
    t = h.tracks()
    assert len(t) == 2 and t[1]["name"] == "WhisperX DE" and t[1]["enabled"] and not t[0]["enabled"]
    assert t[0]["starts"] == [10]


def test_locked_empty_track_is_skipped(tmp_path):
    h = Harness(tmp_path)

    def steps(h):
        h.click("Transcribe")
        h.tick(2)
        h.workbench_hands_over()
        h.tick()

    h.run(steps, timelines=[timeline(tracks=[{"name": "Locked", "locked": True}])])
    t = h.tracks()
    assert t[0]["starts"] == [] and t[1]["name"] == "WhisperX DE" and len(t[1]["starts"]) == 2


def test_end_frame_changed_asks_first(tmp_path):
    h = Harness(tmp_path)
    seen = {}

    def steps(h):
        h.click("Transcribe")
        h.tick(2)
        h.mock.timeline.last = h.mock.timeline.last + 100
        h.workbench_hands_over()
        h.tick()
        seen["question"] = h.text("Status")
        seen["hidden"] = h.mock["items"].Yes.Hidden
        assert h.tracks() == []                     # nothing imported before the answer
        h.click("Yes")
        h.tick()

    h.run(steps, timelines=[timeline()])
    assert not seen["hidden"] and "→" in seen["question"]
    assert h.tracks()[0]["name"] == "WhisperX DE"


def test_end_frame_changed_and_no_keeps_the_srt(tmp_path):
    h = Harness(tmp_path)

    def steps(h):
        h.click("Transcribe")
        h.tick(2)
        h.mock.timeline.last = h.mock.timeline.last - 10
        h.workbench_hands_over()
        h.tick()
        h.click("No")

    h.run(steps, timelines=[timeline()])
    assert h.tracks() == [] and h.job_dirs() == []
    assert len(list(h.last.iterdir())) == 1


def test_timeline_switched_back_by_unique_id(tmp_path):
    h = Harness(tmp_path)

    def steps(h):
        h.click("Transcribe")
        h.tick(2)
        h.mock.timeline = h.mock.timelines[2]       # the user opened another timeline meanwhile
        h.workbench_hands_over()
        h.tick()

    h.run(steps, timelines=[timeline(), timeline(name="Other", id="TL-2")])
    assert h.mock.timeline.id == "TL-1"
    assert h.calls("SetCurrentTimeline")
    assert h.tracks()[0]["name"] == "WhisperX DE"


def test_timeline_gone_keeps_srt(tmp_path):
    h = Harness(tmp_path)
    seen = {}

    def steps(h):
        h.click("Transcribe")
        h.tick(2)
        _, res = h.workbench_hands_over()
        h.mock.timelines[1].api = None              # "deleted"
        h.mock.timelines[1].id = "gone"
        h.tick()
        seen["status"] = h.text("Status")
        seen["srt"] = res.srt

    h.run(steps, timelines=[timeline()])
    assert seen["status"] == h.T("timeline_gone", name="Interview Müller", path=seen["srt"])
    assert seen["srt"].is_file() and h.job_dirs() == []


def test_cancel_while_waiting_removes_the_job(tmp_path):
    h = Harness(tmp_path)

    def steps(h):
        h.click("Transcribe")
        h.tick(2)
        assert len(h.job_dirs()) == 1
        h.click("Cancel")
        assert h.text("Status") == h.T("cancelled")

    h.run(steps, timelines=[timeline()])
    assert h.job_dirs() == [] and h.tracks() == []


def test_closing_while_rendering_stops_and_restores(tmp_path):
    h = Harness(tmp_path)

    def steps(h):
        h.click("Transcribe")
        h.mock.close_window()

    h.run(steps, timelines=[timeline(marks={"video": {"in": 5, "out": 50}, "audio": {"in": 5, "out": 50}})])
    assert h.calls("StopRendering") and h.mock.exited
    assert list(h.mock.renders.values()) == [] and h.mock.page == "edit"
    assert h.mock.timeline.marks.video["in"] == 5
    assert h.job_dirs() == []


def test_render_error_restores_everything(tmp_path):
    h = Harness(tmp_path)
    seen = {}

    def steps(h):
        h.mock.render_error = "Disk full"
        h.click("Transcribe")
        h.tick(2)
        seen["status"] = h.text("Status")

    h.run(steps, timelines=[timeline()])
    assert seen["status"] == h.T("render_failed", why="Disk full")
    assert list(h.mock.renders.values()) == [] and h.mock.page == "edit" and h.job_dirs() == []
    assert (h.mock.format.format, h.mock.format.codec) == ("mov", "H264")
    assert h.commands == []


def test_start_rendering_is_retried_once(tmp_path):
    h = Harness(tmp_path)

    def steps(h):
        h.mock.refuse_start = 1
        h.click("Transcribe")
        h.tick(2)

    h.run(steps, timelines=[timeline()])
    assert len(h.calls("StartRendering")) == 2 and len(h.commands) == 1


def test_no_wav_format_is_an_error(tmp_path):
    h = Harness(tmp_path)
    seen = {}

    def steps(h):
        h.mock.no_wav = True
        h.click("Transcribe")
        seen["status"] = h.text("Status")

    h.run(steps, timelines=[timeline()])
    assert seen["status"] == h.T("render_failed", why=h.T("err_wav"))
    assert h.mock.page == "edit" and h.job_dirs() == []


def test_position_warning_names_the_start_timecode(tmp_path):
    h = Harness(tmp_path)
    seen = {}

    def steps(h):
        h.mock.placement_shift = -90000             # as if Resolve ignored the timeline start
        h.click("Transcribe")
        h.tick(2)
        h.workbench_hands_over()
        h.tick()
        seen["status"] = h.text("Status")

    h.run(steps, timelines=[timeline()])
    assert h.T("position_start_tc") in seen["status"]


def test_playback_running_blocks(tmp_path):
    h = Harness(tmp_path)
    seen = {}

    def steps(h):
        h.mock.playing = True
        h.click("Transcribe")
        seen["status"] = h.text("Status")

    h.run(steps, timelines=[timeline()])
    assert seen["status"] == h.T("playing") and h.mock.page == "edit" and h.job_dirs() == []


def test_left_over_jobs_and_presets_of_the_plugin_are_removed(tmp_path):
    h = Harness(tmp_path)

    def steps(h):
        old = h.wb / wr.TEMP_DIR.name / "old"
        h.mock.renders = _lua_tables(h.lua, [
            {"id": "foreign", "settings": {"TargetDir": "D:/Renders"}, "name": "film.mov", "pct": 0,
             "status": "Ready", "error": "", "ticks_left": 0},
            {"id": "ours", "settings": {"TargetDir": str(old)}, "name": "audio.wav", "pct": 0,
             "status": "Ready", "error": "", "ticks_left": 0}])
        h.mock.presets = _lua_tables(h.lua, ["Default", "WhisperX-Backup-old"])
        h.click("Transcribe")
        h.tick(2)

    h.run(steps, timelines=[timeline()])
    assert [r.id for r in h.mock.renders.values()] == ["foreign"]
    assert list(h.mock.presets.values()) == ["Default"]


# ─── Import SRT … ─────────────────────────────────────────────────────────────

def test_import_srt_with_language_in_the_name(tmp_path):
    h = Harness(tmp_path)
    srt = h.last / "Interview_EN.srt"
    srt.write_text("1\n00:00:02,000 --> 00:00:03,000\nHello\n\n", encoding="utf-8")

    def steps(h):
        h.mock.request_file = str(srt)
        h.click("ImportSrt")
        h.click("ImportSrt")                       # a second import: name exists → "WhisperX EN 2"

    h.run(steps, timelines=[timeline(start=0, start_tc="00:00:00:00")])
    t = h.tracks()
    assert [x["name"] for x in t] == ["WhisperX EN", "WhisperX EN 2"]
    assert t[0]["starts"] == [50] and t[1]["starts"] == [50] and t[1]["enabled"] and not t[0]["enabled"]
    assert h.calls("RequestFile")[0][0].startswith(str(h.last))


def test_import_srt_asks_for_the_language(tmp_path):
    h = Harness(tmp_path)
    srt = tmp_path / "translation.srt"
    srt.write_text("1\n00:00:01,000 --> 00:00:02,000\nMerhaba\n\n", encoding="utf-8")

    def steps(h):
        h.mock.request_file = str(srt)
        h.click("ImportSrt")
        assert not h.mock["items"].Answer.Hidden
        h.mock["items"].Answer.Text = "tr"
        h.click("Yes")

    h.run(steps, timelines=[timeline()])
    assert h.tracks()[0]["name"] == "WhisperX TR"


def test_template_without_configuration_says_so(tmp_path):
    h = Harness(tmp_path, template=TEMPLATE)
    seen = {}

    def steps(h):
        seen["status"] = h.text("Status")
        seen["enabled"] = h.mock["items"].Transcribe.Enabled

    h.run(steps, timelines=[timeline()])
    assert seen["status"] == "not_installed" or "WhisperX" in seen["status"]
    assert seen["enabled"] is False


def test_lua_helpers(tmp_path):
    h = Harness(tmp_path)
    g = h.lua.globals()
    g.WX_TEST = True
    m = h.lua.execute(h.code)
    assert m.lang_from_name("C:/x/Interview_Mueller_DE.srt") == "DE"
    assert m.lang_from_name("talk_en.srt") == "EN"
    assert m.lang_from_name("Final_Cut.srt") is None
    assert m.clean_lang(" de-ch ") == "DE-CH"
    assert m.parse_fps("29.97 DF") == pytest.approx(29.97)
    assert m.exact_fps(29.97) == pytest.approx(30000 / 1001)
    assert m.fmt_dur(3725) == "1:02:05"
    kv = m.parse_kv("\ufeff# comment\nsrt = C:\\a b\\x.srt\nLANG=DE\n\nbroken line\n")
    assert (kv.srt, kv.lang) == ("C:\\a b\\x.srt", "DE")


def test_import_waits_while_the_timeline_plays(tmp_path):
    h = Harness(tmp_path)
    seen = {}

    def steps(h):
        h.click("Transcribe")
        h.tick(2)
        h.workbench_hands_over()
        h.mock.playing = True
        h.tick()
        seen["status"], seen["tracks"] = h.text("Status"), h.tracks()
        h.mock.playing = False
        h.tick()

    h.run(steps, timelines=[timeline()])
    assert seen["status"] == h.T("done_playing") and seen["tracks"] == []
    assert h.tracks()[0]["name"] == "WhisperX DE"


def test_window_comes_to_the_front_with_ok_after_the_import(tmp_path):
    h = Harness(tmp_path)
    seen = {}

    def steps(h):
        h.click("Transcribe")
        h.tick(2)
        seen["close_waiting"] = h.text("Close")
        h.workbench_hands_over()
        h.tick()
        seen["close_done"] = h.text("Close")
        h.click("Transcribe")                       # a new job: the button is "Close" again
        seen["close_new"] = h.text("Close")
        h.click("Cancel")

    h.run(steps, timelines=[timeline()])
    assert seen["close_waiting"] == h.T("btn_close") and seen["close_done"] == h.T("btn_ok")
    assert seen["close_new"] == h.T("btn_close")
    assert h.calls("Raise") and h.calls("ActivateWindow")


def test_layout_is_calculated_again_after_showing(tmp_path):
    h = Harness(tmp_path)

    def steps(h):
        n = len(h.calls("RecalcLayout"))
        h.tick()                                    # the second pass after the event loop drew the window
        assert len(h.calls("RecalcLayout")) == n + 1 >= 2

    h.run(steps, timelines=[timeline()])


def test_progress_of_the_workbench_is_shown_while_waiting(tmp_path):
    h = Harness(tmp_path)
    seen = {}

    def steps(h):
        h.click("Transcribe")
        h.tick(2)
        seen["plain"] = h.text("Status")
        (job_dir,) = h.job_dirs()
        wr.write_progress(wr.find_job(job_dir / "audio.wav"), "running", stage="asr", pct=45)
        h.tick()
        seen["asr"] = h.text("Status")
        wr.write_progress(wr.find_job(job_dir / "audio.wav"), "countdown", n=7)
        h.tick()
        seen["countdown"] = h.text("Status")
        h.click("Cancel")

    h.run(steps, timelines=[timeline()])
    assert h.T("waiting_do") in seen["plain"] and h.T("hint_changes") in seen["plain"]
    assert h.T("wb_asr", pct=45) in seen["asr"] and h.T("wb_countdown", n=7) in seen["countdown"]


def test_gaps_and_fast_subtitles_get_own_tracks_and_the_transcript_stays_active(tmp_path):
    h = Harness(tmp_path)
    seen = {}

    def steps(h):
        h.click("Transcribe")
        h.tick(2)
        h.workbench_hands_over(cues=((1.0, 2.5, "Hallo"), (4.0, 4.5, "Viel zu viel Text für so wenig Zeit")),
                               gaps=[(8.0, 9.5, -4.0)], fast_cps=17)
        h.tick()
        seen["status"] = h.text("Status")

    h.run(steps, timelines=[timeline()])
    t = h.tracks()
    assert [x["name"] for x in t] == ["WhisperX DE", h.T("track_gaps"), h.T("track_fast")]
    assert [x["enabled"] for x in t] == [True, False, False]
    assert t[1]["starts"] == [90000 + 8 * 25] and t[2]["starts"] == [90000 + 4 * 25]      # no In point: no offset
    assert h.T("placed_extra", n=1, track=2, name=h.T("track_gaps")) in seen["status"]
    assert h.job_dirs() == []                           # the extra SRTs are deleted with the job folder


def test_three_check_tracks_in_their_order_and_the_transcript_stays_active(tmp_path):
    h = Harness(tmp_path)
    seen = {}

    def steps(h):
        h.click("Transcribe")
        h.tick(2)
        h.workbench_hands_over(cues=((1.0, 2.5, "Hallo Rafah"), (4.0, 4.5, "Viel zu viel Text für so wenig Zeit")),
                               gaps=[(8.0, 9.5, -4.0)], fast_cps=17,
                               score=[(1.6, 2.1, "unsicher: Rafah 0,28"), (12.0, 12.5, "unsicher: Gaza 0,31")])
        h.tick()
        seen["status"] = h.text("Status")

    h.run(steps, timelines=[timeline()])
    t = h.tracks()
    assert [x["name"] for x in t] == ["WhisperX DE", h.T("track_gaps"), h.T("track_fast"), h.T("track_score")]
    assert h.T("track_score") == "WhisperX unsicher"
    assert [x["enabled"] for x in t] == [True, False, False, False]
    assert t[3]["starts"] == [90000 + 40, 90000 + 12 * 25]                           # 1.6 s = 40 frames
    assert h.T("placed_extra", n=2, track=4, name=h.T("track_score")) in seen["status"]
    assert h.job_dirs() == []                           # the extra SRTs are deleted with the job folder


def test_score_track_alone_takes_the_next_free_track(tmp_path):
    h = Harness(tmp_path, lang="en")

    def steps(h):
        h.click("Transcribe")
        h.tick(2)
        h.workbench_hands_over(score=[(4.2, 4.7, "unsure: Welt 0.12")])
        h.tick()

    h.run(steps, timelines=[timeline()])
    assert [x["name"] for x in h.tracks()] == ["WhisperX DE", "WhisperX unsure"]
    assert [x["enabled"] for x in h.tracks()] == [True, False]


def test_language_and_mode_chosen_in_the_plugin_go_into_the_job(tmp_path):
    h = Harness(tmp_path)
    seen = {}

    def steps(h):
        assert list(h.mock["items"].Lang.entries.values())[0] == h.T("opt_workbench")
        h.mock.choose("Lang", 4)                       # Turkish
        h.mock.choose("Mode", 2)                       # word by word
        h.click("Transcribe")
        h.tick(2)
        (job_dir,) = h.job_dirs()
        seen["job"] = wr.find_job(job_dir / "audio.wav")
        h.click("Cancel")

    h.run(steps, timelines=[timeline()])
    assert (seen["job"].language, seen["job"].mode, seen["job"].use_filter) == ("tr", "word", False)


def test_smooth_display_chosen_in_the_plugin_goes_into_the_job_and_stays(tmp_path):
    h = Harness(tmp_path)
    seen = {}

    def steps(h):
        seen["start"] = list(h.mock["items"].Smooth.entries.values())
        h.click("Transcribe")
        h.tick(2)
        (job_dir,) = h.job_dirs()
        seen["default"] = wr.find_job(job_dir / "audio.wav").smooth
        h.click("Cancel")
        h.mock.choose("Smooth", 2)                     # off
        seen["saved"] = wr.read_kv(h.last / "plugin.txt")
        h.click("Transcribe")
        h.tick(2)
        (job_dir,) = h.job_dirs()
        seen["off"] = wr.find_job(job_dir / "audio.wav").smooth
        h.click("Cancel")

    h.run(steps, timelines=[timeline()])
    assert seen["start"] == [h.T("opt_workbench"), h.T("opt_on"), h.T("opt_off")]
    assert seen["default"] is None and seen["off"] is False and seen["saved"]["smooth"] == "0"

    h2 = Harness(tmp_path)

    def second(h):
        seen["index"] = h.mock["items"].Smooth.CurrentIndex

    h2.run(second, timelines=[timeline()])
    assert seen["index"] == 2


def test_audio_filter_chosen_in_the_plugin_goes_into_the_job_and_stays(tmp_path):
    h = Harness(tmp_path)
    seen = {}

    def steps(h):
        assert h.mock["items"].Filter.Checked is False        # default: off, like the INI template
        h.mock.check("Filter", True)
        seen["saved"] = wr.read_kv(h.last / "plugin.txt")      # saved at once, not only on "Close"
        h.click("Transcribe")
        h.tick(2)
        (job_dir,) = h.job_dirs()
        seen["job"] = wr.find_job(job_dir / "audio.wav")
        h.click("Cancel")

    h.run(steps, timelines=[timeline()])
    assert seen["saved"]["filter"] == "1" and seen["job"].use_filter is True

    h2 = Harness(tmp_path)

    def second(h):
        seen["checked"] = h.mock["items"].Filter.Checked

    h2.run(second, timelines=[timeline()])
    assert seen["checked"] is True


def test_second_hand_over_of_the_same_timeline_places_its_own_subtitles(tmp_path):
    # Resolve does not read a path again that is already in the media pool (the mock does the
    # same) - word by word first, then sentences: the second track must get the sentences
    h = Harness(tmp_path)
    words = ((1.0, 1.5, "Guten"), (1.5, 2.0, "Morgen"), (2.0, 2.5, "allerseits"))
    sentence = ((1.0, 2.5, "Guten Morgen allerseits"),)

    def steps(h):
        for stamp, cues in (("20261105-150000", words), ("20261105-151000", sentence)):
            h.click("Transcribe")
            h.tick(2)
            h.workbench_hands_over(cues=cues, stamp=stamp)
            h.tick()

    h.run(steps, timelines=[timeline(start=0, start_tc="00:00:00:00")])
    t = h.tracks()
    assert [x["name"] for x in t] == ["WhisperX DE", "WhisperX DE 2"]
    assert len(t[0]["starts"]) == 3 and len(t[1]["starts"]) == 1


def test_fewer_subtitles_on_the_track_than_in_the_srt_are_reported(tmp_path):
    h = Harness(tmp_path)
    seen = {}

    def steps(h):
        h.mock.max_place = 1
        h.click("Transcribe")
        h.tick(2)
        h.workbench_hands_over()
        h.tick()
        seen["status"] = h.text("Status")

    h.run(steps, timelines=[timeline()])
    assert h.T("count_off", placed=1, track=1, cues=2) in seen["status"]


def test_import_srt_reads_a_changed_file_again(tmp_path):
    # e.g. the last SRT corrected in Subtitle Edit and imported once more
    h = Harness(tmp_path)
    srt = tmp_path / "Talk_EN.srt"
    srt.write_text("1\n00:00:02,000 --> 00:00:03,000\nHello\n\n", encoding="utf-8")

    def steps(h):
        h.mock.request_file = str(srt)
        h.click("ImportSrt")
        srt.write_text("1\n00:00:02,000 --> 00:00:03,000\nHello\n\n2\n00:00:04,000 --> 00:00:05,000\nagain\n\n",
                       encoding="utf-8")
        h.click("ImportSrt")

    h.run(steps, timelines=[timeline(start=0, start_tc="00:00:00:00")])
    t = h.tracks()
    assert [len(x["starts"]) for x in t] == [1, 2]
    copies = sorted(p.name for p in h.last.glob("Talk_EN_*.srt"))
    assert len(copies) == 2 and srt.exists()                    # copies in resolve_temp, the file stays


def test_window_position_and_choices_are_remembered(tmp_path):
    h = Harness(tmp_path)

    def first(h):
        h.mock.choose("Mode", 3)                       # raw
        h.mock.move_to = None
        h.mock["items"].WhisperXWin.Geometry = h.lua.table_from([300, 200, 700, 500])
        h.mock.close_window()

    h.run(first, timelines=[timeline()])
    saved = wr.read_kv(h.last / "plugin.txt")
    assert (saved["mode"], saved["geometry"]) == ("raw", "300,200,700,500")

    h2 = Harness(tmp_path)
    seen = {}

    def second(h):
        seen["geometry"] = list(h.mock.window_spec.Geometry.values())
        seen["mode"] = h.mock["items"].Mode.CurrentIndex

    h2.run(second, timelines=[timeline()])
    assert seen == {"geometry": [300, 200, 700, 500], "mode": 3}


def test_unusable_saved_geometry_is_ignored(tmp_path):
    h = Harness(tmp_path)
    g = h.lua.globals()
    g.WX_TEST = True
    m = h.lua.execute(h.code)
    for bad in ("", "1,2,3", "0,0,100,100", "-5000,0,700,500", "0,0,99999,500"):
        assert m.saved_geometry(h.lua.table_from({"geometry": bad, "layout": "5"})) is None
    assert list(m.saved_geometry(h.lua.table_from({"geometry": "10,20,600,320", "layout": "5"})).values()) == \
        [10, 20, 600, 320]
    # Resolve 21.2 reported 505 wide although the minimum is 520 - restore it anyway
    assert list(m.saved_geometry(h.lua.table_from({"geometry": "260,180,505,320", "layout": "5"})).values()) == \
        [260, 180, 505, 320]
    # saved for another arrangement of the rows: too low or too high for this one
    for layout in ("2", "3", "4"):
        assert m.saved_geometry(h.lua.table_from({"geometry": "10,20,600,392", "layout": layout})) is None
    # saved by an older plugin (no layout key): its start size was too big - start with the new one
    assert m.saved_geometry(h.lua.table_from({"geometry": "10,20,640,460"})) is None


def test_language_from_a_name_with_date_and_time(tmp_path):
    h = Harness(tmp_path)
    h.lua.globals().WX_TEST = True
    m = h.lua.execute(h.code)
    assert m.lang_from_name("C:/x/Timeline_6_TR_20261105-151530.srt") == "TR"
    assert m.lang_from_name("Timeline_6_20261105-151530.srt") is None


# ─── characters per line and lines per subtitle ───────────────────────────────

def test_characters_and_lines_go_into_the_job_and_stay(tmp_path):
    h = Harness(tmp_path)
    seen = {}

    def steps(h):
        assert h.mock["items"].Chars.kind == "SpinBox"
        h.mock.set_number("Chars", 30)
        h.mock.set_number("Lines", 1)
        seen["saved"] = wr.read_kv(h.last / "plugin.txt")
        h.click("Transcribe")
        h.tick(2)
        (job_dir,) = h.job_dirs()
        seen["job"] = wr.find_job(job_dir / "audio.wav")
        h.click("Cancel")

    h.run(steps, timelines=[timeline()])
    assert (seen["saved"]["cue_chars"], seen["saved"]["lines"]) == ("30", "1")
    assert (seen["job"].cue_chars, seen["job"].lines) == (30, 1)

    def second(h):
        seen["again"] = (h.mock["items"].Chars.Value, h.mock["items"].Lines.Value)

    Harness(tmp_path).run(second, timelines=[timeline()])
    assert seen["again"] == (30, 1)


@pytest.mark.parametrize("layout", ["default_cue_chars = 74\ndefault_lines = 2",
                                    "default_chars = 37\ndefault_lines = 2"])     # INI with characters per line
def test_characters_and_lines_start_with_the_values_of_the_ini(tmp_path, layout):
    h = Harness(tmp_path)
    (h.wb / "whisper_tool.ini").write_text(f"[Layout]\n{layout}\n", encoding="utf-8")
    seen = {}

    def steps(h):
        seen["values"] = (h.mock["items"].Chars.Value, h.mock["items"].Lines.Value)

    h.run(steps, timelines=[timeline()])
    assert seen["values"] == (74, 2)


def test_saved_characters_per_line_count_for_the_whole_subtitle(tmp_path):
    h = Harness(tmp_path)
    (h.last / "plugin.txt").write_text("chars=42\nlines=2\n", encoding="utf-8")
    seen = {}

    def steps(h):
        seen["values"] = (h.mock["items"].Chars.Value, h.mock["items"].Lines.Value)

    h.run(steps, timelines=[timeline()])
    assert seen["values"] == (84, 2)


def test_characters_and_lines_are_greyed_out_for_word_by_word_and_raw(tmp_path):
    h = Harness(tmp_path)
    seen = []

    def steps(h):
        for index in (1, 2, 3, 0):                     # sentences, word by word, raw, Workbench default
            h.mock.choose("Mode", index)
            seen.append((h.mock["items"].Chars.Enabled, h.mock["items"].LinesLabel.Enabled))

    h.run(steps, timelines=[timeline()])
    assert seen == [(True, True), (False, False), (False, False), (True, True)]


def test_without_a_spinbox_a_text_field_is_checked_before_rendering(tmp_path):
    h = Harness(tmp_path)
    h.mock.no_spinbox = True
    seen = {}

    def steps(h):
        assert h.mock["items"].Chars.kind == "LineEdit"
        h.mock.set_number("Chars", "abc")
        h.click("Transcribe")
        seen["status"], seen["dirs"] = h.text("Status"), h.job_dirs()
        h.mock.set_number("Chars", "38")
        h.click("Transcribe")
        h.tick(2)
        (job_dir,) = h.job_dirs()
        seen["job"] = wr.find_job(job_dir / "audio.wav")
        h.click("Cancel")

    h.run(steps, timelines=[timeline()])
    assert seen["status"] == h.T("err_numbers", chars_lo=10, chars_hi=400, lines_lo=1, lines_hi=5)
    assert seen["dirs"] == [] and seen["job"].cue_chars == 38


# ─── Plugin window closes after the import ────────────────────────────────────

def closing_round(tmp_path, shift=0, **hand_over):
    h = Harness(tmp_path)
    seen, clock = {}, [1000]

    def steps(h):
        h.lua.globals().os.time = lambda *a: clock[0]
        h.mock.placement_shift = shift
        h.click("Transcribe")
        h.tick(2)
        h.workbench_hands_over(**hand_over)
        h.tick()
        seen["after_import"] = h.text("Status")
        clock[0] += 4
        h.tick()
        seen["after_4s"] = h.text("Status")
        seen["exited_early"] = bool(h.mock.exited)
        clock[0] += 6
        h.tick()

    h.run(steps, timelines=[timeline()])
    return h, seen


def test_window_closes_after_the_set_time_and_counts_down(tmp_path):
    h, seen = closing_round(tmp_path, close_window=10)
    assert seen["after_import"].endswith(h.T("closing", n=10))
    assert seen["after_4s"].endswith(h.T("closing", n=6))
    assert not seen["exited_early"] and h.mock.exited


def test_window_stays_open_without_close_time(tmp_path):
    h, seen = closing_round(tmp_path)
    assert h.T("closing", n=10) not in seen["after_import"] and not h.mock.exited


@pytest.mark.parametrize("close_on_warning", [False, True])
def test_window_after_a_warning_closes_only_when_allowed(tmp_path, close_on_warning):
    h, seen = closing_round(tmp_path, shift=-90000, close_window=10, close_on_warning=close_on_warning)
    assert h.T("position_start_tc") in seen["after_import"]
    assert bool(h.mock.exited) == close_on_warning


def test_transcribe_stops_the_countdown(tmp_path):
    h = Harness(tmp_path)
    clock = [1000]

    def steps(h):
        h.lua.globals().os.time = lambda *a: clock[0]
        h.click("Transcribe")
        h.tick(2)
        h.workbench_hands_over(close_window=10)
        h.tick()
        h.mock.playing = True                       # "Transcribe" is refused, the plugin stays idle
        h.click("Transcribe")
        clock[0] += 20
        h.tick()

    h.run(steps, timelines=[timeline()])
    assert not h.mock.exited


SONG = "C:\\Musik\\Gece Üç.wav"


def test_lyrics_mode_writes_the_audio_clips_of_the_range_into_the_job(tmp_path):
    h = Harness(tmp_path)
    seen = {}

    def steps(h):
        h.mock.choose("Mode", 5)                       # lyrics, word by word
        h.click("Transcribe")
        h.tick(2)
        (job_dir,) = h.job_dirs()
        seen["job"] = wr.find_job(job_dir / "audio.wav")
        h.click("Cancel")

    audio = [{"clips": [{"start": 90000, "frames": 250, "src_start": 0, "src_end": 10, "path": SONG},
                        {"start": 91000, "frames": 500, "left": 250, "path": SONG, "old": True},
                        {"start": 92000, "frames": 100, "src_start": 0, "src_end": 4, "path": SONG, "enabled": False},
                        {"start": 200000, "frames": 100, "src_start": 0, "src_end": 4, "path": SONG}]},
             {"enabled": False, "clips": [{"start": 90000, "frames": 100, "src_start": 0, "src_end": 4, "path": "x"}]}]
    h.run(steps, timelines=[timeline(audio=audio)])
    assert seen["job"].mode == "lyrics_word"
    assert seen["job"].clips == ((90000, 250, 0.0, 10.0, SONG), (91000, 500, 10.0, 30.0, SONG))


def test_speech_modes_write_no_audio_clips(tmp_path):
    h = Harness(tmp_path)
    seen = {}

    def steps(h):
        h.mock.choose("Mode", 2)
        h.click("Transcribe")
        h.tick(2)
        (job_dir,) = h.job_dirs()
        seen["job"] = wr.find_job(job_dir / "audio.wav")
        h.click("Cancel")

    h.run(steps, timelines=[timeline(audio=[{"clips": [{"start": 90000, "frames": 250, "src_start": 0,
                                                         "src_end": 10, "path": SONG}]}])])
    assert seen["job"].clips == ()


def test_layout_filter_and_flickerfree_are_greyed_out_for_lyrics(tmp_path):
    h = Harness(tmp_path)
    seen = []

    def steps(h):
        for index in (4, 5, 1):                        # lyrics song lines, lyrics word by word, sentences
            h.mock.choose("Mode", index)
            items = h.mock["items"]
            seen.append((items.Chars.Enabled, items.Filter.Enabled, items.Smooth.Enabled))

    h.run(steps, timelines=[timeline()])
    assert seen == [(False, False, False), (False, False, False), (True, True, True)]


# ─── Close, cancel and checks before the import ───────────────────────────────

def waiting(h, **progress):
    h.click("Transcribe")
    h.tick(2)
    (job_dir,) = h.job_dirs()
    if progress:
        wr.write_progress(wr.find_job(job_dir / "audio.wav"), **progress)
        h.tick()
    return job_dir


def test_answer_after_a_changed_end_checks_playback_and_timeline_again(tmp_path):
    h = Harness(tmp_path)

    def steps(h):
        waiting(h)
        h.mock.timeline.last = h.mock.timeline.last + 100
        h.workbench_hands_over()
        h.tick()
        h.mock.timeline = h.mock.timelines[2]
        h.mock.page, h.mock.playing = "color", True
        h.click("Yes")
        h.tick()
        assert h.text("Status") == h.T("done_playing") and h.mock.page == "color"
        h.mock.playing = False
        h.tick()

    other = timeline(name="Other", id="TL-2", tracks=[{"name": "Own", "enabled": True,
                                                       "items": [{"start": 90000, "stop": 90100, "text": "x"}]}])
    h.run(steps, timelines=[timeline(), other])
    assert h.mock.timeline.id == "TL-1" and [t["name"] for t in h.tracks()] == ["WhisperX DE"]
    assert len(h.mock.timelines[2].tracks[1]["items"]) == 1


@pytest.mark.parametrize("page", ["edit", "color"])
def test_import_srt_is_refused_during_playback(tmp_path, page):
    h = Harness(tmp_path)
    srt = tmp_path / "Talk_EN.srt"
    srt.write_text("1\n00:00:02,000 --> 00:00:03,000\nHello\n\n", encoding="utf-8")

    def steps(h):
        h.mock.request_file, h.mock.page, h.mock.playing = str(srt), page, True
        h.click("ImportSrt")
        assert h.text("Status") == h.T("playing") and h.mock.page == page

    h.run(steps, timelines=[timeline()])
    assert h.tracks() == []


def test_playback_started_during_the_language_question(tmp_path):
    h = Harness(tmp_path)
    srt = tmp_path / "Talk.srt"
    srt.write_text("1\n00:00:02,000 --> 00:00:03,000\nHello\n\n", encoding="utf-8")

    def steps(h):
        h.mock.request_file = str(srt)
        h.click("ImportSrt")
        assert h.mock["items"].Cancel.Enabled is False      # "No" already reads "Cancel"
        h.mock.playing = True
        h.click("Yes")
        assert h.text("Status") == h.T("playing") and h.mock["items"].ImportSrt.Enabled is True

    h.run(steps, timelines=[timeline()])
    assert h.tracks() == []


def test_import_without_a_copy_warns_about_a_changed_file(tmp_path):
    h = Harness(tmp_path)
    srt = tmp_path / "Fußabdrücke_DE.srt"
    srt.write_text("1\n00:00:02,000 --> 00:00:03,000\nHallo\n\n", encoding="utf-8")

    def steps(h):
        # like Resolve's Lua on Windows: io.open cannot open non-ASCII paths
        h.lua.execute(r"""local o = io.open
          io.open = function(p, m) if p:find("[\128-\255]") then return nil, "No such file" end return o(p, m) end""")
        h.mock.request_file = str(srt)
        h.click("ImportSrt")
        assert h.text("Status").startswith(h.T("no_copy")) and len(h.tracks()) == 1

    h.run(steps, timelines=[timeline()])


def test_cancel_removes_the_progress_file_too(tmp_path):
    h = Harness(tmp_path)

    def steps(h):
        waiting(h, state="running", stage="asr", pct=17)
        h.click("Cancel")
        assert h.job_dirs() == []

    h.run(steps, timelines=[timeline()])


def test_closing_while_a_job_waits_asks_first(tmp_path):
    h = Harness(tmp_path)

    def steps(h):
        job_dir = waiting(h, state="done")
        (job_dir / "audio.srt").write_text("corrected", encoding="utf-8")
        h.mock.close_window()
        assert h.text("Status") == h.T("ask_close") and not h.mock.exited
        h.click("No")
        h.tick()
        assert h.T("wb_done") in h.text("Status") and (job_dir / "job.txt").is_file()
        h.click("Close")
        h.click("Yes")
        assert h.mock.exited and wr.find_job(job_dir / "audio.wav") is None

    h.run(steps, timelines=[timeline()])


def test_second_close_during_the_question_closes(tmp_path):
    h = Harness(tmp_path)

    def steps(h):
        waiting(h)
        h.mock.close_window()
        assert not h.mock.exited
        h.mock.close_window()
        assert h.mock.exited and h.job_dirs() == []

    h.run(steps, timelines=[timeline()])


def test_result_that_arrives_during_the_close_question_is_imported_after_no(tmp_path):
    h = Harness(tmp_path)

    def steps(h):
        waiting(h)
        h.click("Close")
        h.workbench_hands_over()
        h.tick(2)
        assert h.tracks() == []
        h.click("No")
        h.tick()

    h.run(steps, timelines=[timeline()])
    assert [t["name"] for t in h.tracks()] == ["WhisperX DE"]


def test_closed_workbench_is_shown_with_the_way_back(tmp_path):
    h = Harness(tmp_path)

    def steps(h):
        job_dir = waiting(h, state="cancelled", reason="closed")
        assert h.T("wb_closed", path=job_dir / "audio.wav") in h.text("Status")
        wr.write_progress(wr.find_job(job_dir / "audio.wav"), "cancelled")
        h.tick()
        assert h.T("wb_cancelled") in h.text("Status")
        h.click("Cancel")

    h.run(steps, timelines=[timeline()])


def test_progress_is_shown_after_a_failed_start(tmp_path):
    h = Harness(tmp_path)

    def steps(h):
        h.lua.globals().os.execute = h.lua.eval("function() return 1 end")
        job_dir = waiting(h)
        h.tick()
        assert h.T("launch_failed", path=job_dir / "audio.wav") in h.text("Status")
        h.click("Close")
        h.click("No")
        h.tick()
        assert h.T("launch_failed", path=job_dir / "audio.wav") in h.text("Status")
        wr.write_progress(wr.find_job(job_dir / "audio.wav"), "running", stage="asr", pct=55)
        h.tick()
        assert h.T("wb_asr", pct=55) in h.text("Status")
        h.click("Cancel")

    h.run(steps, timelines=[timeline()])


def test_another_project_keeps_the_job(tmp_path):
    h = Harness(tmp_path)

    def steps(h):
        waiting(h)
        h.workbench_hands_over(gaps=[(1.0, 2.0, 5.0)])
        h.mock.project_id = "PR-2"
        h.tick()
        assert h.text("Status") == h.T("other_project", name="Test project") and len(h.job_dirs()) == 1
        h.mock.project_id = "PR-1"
        h.tick()

    h.run(steps, timelines=[timeline()])
    assert [t["name"] for t in h.tracks()] == ["WhisperX DE", "WhisperX Lücken"]


def test_changing_a_field_stops_the_countdown(tmp_path):
    h = Harness(tmp_path)
    clock = [1000]

    def steps(h):
        h.lua.globals().os.time = lambda *a: clock[0]
        waiting(h)
        h.workbench_hands_over(close_window=10)
        h.tick()
        h.mock.choose("Mode", 2)
        clock[0] += 30
        h.tick()
        assert h.T("closing", n=10) not in h.text("Status") and h.T("placed", n=2, track=1, name="WhisperX DE") == h.text("Status")

    h.run(steps, timelines=[timeline()])
    assert not h.mock.exited


def test_window_on_a_monitor_left_of_or_above_the_main_one(tmp_path):
    h = Harness(tmp_path)
    h.lua.globals().WX_TEST = True
    m = h.lua.execute(h.code)
    for g in ("-1500,200,600,320", "300,-900,600,320"):
        assert m.saved_geometry(h.lua.table_from({"geometry": g, "layout": "5"})) is not None


def test_a_warning_stands_above_the_result(tmp_path):
    h, seen = closing_round(tmp_path, shift=-90000)
    text = seen["after_import"]
    assert text.index(h.T("position_start_tc")) < text.index(h.T("placed", n=2, track=1, name="WhisperX DE"))
def test_lyrics_job_renders_nothing(tmp_path):
    h = Harness(tmp_path)
    seen = {}

    def steps(h):
        h.mock.choose("Mode", 4)
        before = len(list(h.mock.calls.values()))
        h.click("Transcribe")
        seen["calls"] = [c[1] for c in list(h.mock.calls.values())[before:]]
        (job_dir,) = h.job_dirs()
        seen["job"], seen["dir"] = wr.find_job(job_dir / "audio.wav"), job_dir
        seen["cancel"] = h.mock["items"].Cancel.Enabled
        h.workbench_hands_over()
        h.tick()
        seen["status"] = h.text("Status")

    h.run(steps, timelines=[timeline(marks={"video": {"in": 100, "out": 599}, "audio": {"in": 100, "out": 599}}, audio=[{"clips": [{"start": 90000, "frames": 1250, "src_start": 0, "src_end": 50, "path": SONG}]}])])
    print(seen, h.mock.launched)
    assert not {"OpenPage", "AddRenderJob", "StartRendering", "SetRenderSettings", "SaveAsNewRenderPreset"} & set(seen["calls"])
    assert (seen["job"].in_frame, seen["job"].out_frame, seen["job"].whole) == (90100, 90599, False)
    assert seen["cancel"] and not seen["dir"].exists()


def test_lyrics_job_without_a_folder_names_the_reason(tmp_path):
    h = Harness(tmp_path)
    seen = {}

    def steps(h):
        h.mock.choose("Mode", 4)
        import shutil
        shutil.rmtree(tmp_path / "wb" / "resolve_temp", ignore_errors=True)
        seen["root"] = str(h.last)
        h.click("Transcribe")
        seen["s"] = h.text("Status")

    h.run(steps, timelines=[timeline()])
    print(seen)
