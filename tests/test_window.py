"""The main window with a fake engine; skipped without a display."""

import os
import sys
import time

import pytest

import wt_core as core
import wt_i18n as i18n
import wt_resolve as wr
from helpers import ROOT

tk = pytest.importorskip("tkinter")
wt = pytest.importorskip("whisper_tool")
APPS = []          # kept until the end: a worker thread of a later test must not free Tk objects


@pytest.fixture
def window(tmp_path, monkeypatch):
    try:
        tk.Tk().destroy()
    except tk.TclError as e:
        pytest.skip(f"no display: {e}")
    ran, awake, boxes = [], [], []

    def process(self, path, opts):
        kind, src, out = core.resolve_input(path, self.cfg)
        ran.append((src.name, opts))
        end = time.time() + app_state["seconds"]
        while time.time() < end:
            self._check_cancel()
            time.sleep(0.005)
        core.write_srt(out, [(1, 2, ["machine"])])
        return {"kind": kind, "input": src, "output": out, "language": "de", "mode": "sentence", "cues": 1}

    app_state = {"seconds": 0.05}
    monkeypatch.setattr(core.Engine, "process", process)
    monkeypatch.setattr(core, "check_environment", lambda cfg: [])
    monkeypatch.setattr(wr, "plugin_status", lambda *a: ("missing", None))
    monkeypatch.setattr(wr, "write_last_srt", lambda folder, name, text, enc: tmp_path / name)
    monkeypatch.setattr(wt, "keep_awake", awake.append)
    monkeypatch.setattr(wt, "SHUTDOWN_LOG", tmp_path / "shutdown.log")
    monkeypatch.setattr(wt.App, "POLL_MS", 5)
    for name in ("_start_ipc", "_cleanup_resolve_jobs"):
        monkeypatch.setattr(wt.App, name, lambda self: None)
    for name in ("showinfo", "showerror", "showwarning", "askyesno"):
        monkeypatch.setattr(wt.messagebox, name, lambda *a, _n=name, **k: boxes.append((_n, a[-1])) or True)
    monkeypatch.setattr(sys, "stdout", sys.stdout)
    monkeypatch.setattr(sys, "stderr", sys.stderr)

    def start(*files, auto_start=True, **ini):
        text = (ROOT / "whisper_tool.example.ini").read_text(encoding="utf-8")
        for section, values in {"Menu": {"timeout": 0}, "System": {"update_check": 0}, **ini}.items():
            for key, value in values.items():
                path = tmp_path / "whisper_tool.ini"
                path.write_text(text, encoding="utf-8")
                core.save_ini(path, {(section, key): str(value)})
                text = path.read_text(encoding="utf-8")
        app = wt.App(tmp_path / "whisper_tool.ini", [str(f) for f in files], auto_start)
        APPS.append(app)
        app.ran, app.awake, app.boxes, app.fake = ran, awake, boxes, app_state
        app.log_of = lambda: app.log_text.get("1.0", "end")
        app.update()
        return app

    yield start
    for app in APPS:
        try:
            tk.Tk.destroy(app)
        except tk.TclError:
            pass


def pump(app, until=lambda: False, seconds=5.0):
    end = time.time() + seconds
    while time.time() < end and not until():
        app.update()
        time.sleep(0.005)
    return until()


def finish(app):
    assert pump(app, lambda: not app._running() and app.b_start.instate(["!disabled"]))


def media(tmp_path, *names):
    out = []
    for n in names:
        p = tmp_path / n
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(b"x")
        out.append(p)
    return out


def make_job(tmp_path, name, **kw):
    folder = tmp_path / name
    media(folder, "audio.wav")
    job = wr.ResolveJob(folder=folder, audio="audio.wav", job_id=name, timeline=name, fps=25.0, start_frame=0,
                        in_frame=0, out_frame=250, end_frame=251, whole=True, **kw)
    wr.write_kv(folder / "job.txt", job.values())
    return folder / "audio.wav"


def names(app):
    return [n for n, _ in app.ran]


def states(app):
    return [it["state"] for it in app.items.values()]


def countdown_over(app):
    app.countdown = 0
    app._tick(app._countdown_run)


# ─── Which files run ──────────────────────────────────────────────────────────

def test_start_takes_the_new_file_not_the_selected_finished_one(window, tmp_path):
    a, b = media(tmp_path, "A.mp4", "B.mp4")
    app = window(a)
    app.start()
    finish(app)
    app.tree.selection_set(app.tree.get_children())
    app.add_files([b])
    app.start()
    finish(app)
    assert names(app) == ["A.mp4", "B.mp4"]


def test_countdown_starts_every_file_that_arrived_by_itself(window, tmp_path):
    a, b, own = media(tmp_path, "A.mp4", "B.mp4", "own.mp4")
    app = window(a, Menu={"timeout": 15}, Resolve={"countdown": 10})
    app.add_files([own])                     # added in the window: waits for Start
    app._remote_files([str(b)])
    app._remote_files([str(make_job(tmp_path, "J1"))])
    countdown_over(app)
    finish(app)
    assert names(app) == ["A.mp4", "B.mp4", "audio.wav"]
    assert states(app) == ["done", "wait", "done", "done"]


def test_a_stopped_countdown_forgets_its_files(window, tmp_path):
    a, b = media(tmp_path, "A.mp4", "B.mp4")
    app = window(a, Menu={"timeout": 15})
    app._stop_countdown()
    app._remote_files([str(b)])
    countdown_over(app)
    finish(app)
    assert names(app) == ["B.mp4"]


def test_a_job_without_countdown_waits_for_start(window, tmp_path):
    a, = media(tmp_path, "A.mp4")
    app = window(a, Menu={"timeout": 15}, Resolve={"countdown": 0})
    app._remote_files([str(make_job(tmp_path, "J1"))])
    countdown_over(app)
    finish(app)
    assert names(app) == ["A.mp4"] and states(app) == ["done", "wait"]


def test_restart_takes_unfinished_files_and_starts_no_countdown(window, tmp_path, monkeypatch):
    a, b = media(tmp_path, "A.mp4", "B.mp4")
    app = window(a, auto_start=False, Menu={"timeout": 15})
    assert app.countdown is None
    app.start()
    finish(app)
    app.add_files([b])
    calls = []
    monkeypatch.setattr(wt.subprocess, "Popen", lambda cmd, **k: calls.append(cmd))
    monkeypatch.setattr(os, "_exit", lambda code: None)
    app.restart()
    assert calls[0][calls[0].index("--fresh") + 1:] == [str(b)]


@pytest.mark.parametrize("job, offered", [(False, True), (True, False)])
def test_restart_is_not_offered_with_an_open_job(window, tmp_path, monkeypatch, job, offered):
    app = window(*([make_job(tmp_path, "J1")] if job else media(tmp_path, "A.mp4")), Resolve={"countdown": 0})
    restarted = []
    monkeypatch.setattr(app, "restart", lambda: restarted.append(1))
    dialog = wt.SettingsDialog(app)
    var = dialog.vars[("System", "ui_language")]
    var.set("Türkçe")
    dialog._save()
    assert bool(restarted) is offered


@pytest.mark.parametrize("name, expected", [("A.mp4", 1), ("A.json", 0)])
def test_whisperx_loads_ahead_only_for_speech_and_after_the_check(window, tmp_path, monkeypatch, name, expected):
    loads = []
    monkeypatch.setattr(core, "preload", lambda: loads.append(1))
    monkeypatch.setattr(wt.App, "run_check", lambda self, *a, **k: None)
    app = window(*media(tmp_path, name))
    app._checked = app._preloaded = False
    loads.clear()
    app._preload()
    assert loads == []
    for _ in range(2):
        app._show_check([], False, None)
    assert pump(app, lambda: len(loads) >= expected) and len(loads) == expected


# ─── File list ────────────────────────────────────────────────────────────────

def test_messages_about_files_that_are_not_added(window, tmp_path):
    a, srt = media(tmp_path, "A.mp4", "A.srt")
    (tmp_path / "empty").mkdir()
    app = window(a)
    app.add_files([a, srt, tmp_path / "empty"])
    assert len(app.items) == 1
    for text in (i18n.Tn("main.already_listed", 1), i18n.T("main.srt_skipped", name="A.srt"),
                 i18n.T("main.folder_empty", path=tmp_path / "empty")):
        assert text in app.log_of()


def test_two_sources_of_one_srt_are_named(window, tmp_path):
    app = window(*media(tmp_path, "Interview.mp4", "Interview.wav", "Interview.json"))
    assert app.log_of().count(i18n.T("main.same_output", a="Interview.mp4", b="Interview.wav", name="Interview.srt")) == 1
    assert "Interview.json" not in app.log_of()


def test_an_unreadable_folder_does_not_stop_the_window(window, tmp_path, monkeypatch):
    a, = media(tmp_path, "A.mp4")
    app = window()
    real = wt.Path.iterdir
    (tmp_path / "closed").mkdir()

    def iterdir(self):
        if self.name == "closed":
            raise PermissionError(13, "Permission denied", str(self))
        return real(self)
    monkeypatch.setattr(wt.Path, "iterdir", iterdir)
    app.q.put(("remote", [str(tmp_path / "closed")]))
    app.q.put(("remote", [str(a)]))
    assert pump(app, lambda: app.items)
    assert "Permission denied" in app.log_of()


def test_the_queue_goes_on_after_an_exception_and_behind_a_dialog(window, tmp_path, monkeypatch):
    app = window()
    monkeypatch.setattr(app, "_remote_files", lambda paths: 1 / 0)
    app.report_callback_exception = lambda *a: None
    app.q.put(("remote", []))
    pump(app, seconds=0.05)

    def dialog(*args):
        app.q.put(("log", "behind the dialog\n"))
        assert pump(app, lambda: "behind the dialog" in app.log_of(), 2)
        seen.append(1)
    seen = []
    monkeypatch.setattr(app, "_show_check", dialog)
    app.q.put(("check", [], False, None))
    assert pump(app, lambda: seen)


# ─── Options, end of a run ────────────────────────────────────────────────────

def test_options_are_locked_during_a_run(window, tmp_path):
    app = window(*media(tmp_path, "A.mp4"))
    app.fake["seconds"] = 0.3
    app.start()
    widgets = app.w_options + [app.e_prompt]
    assert all(w.instate(["disabled"]) for w in widgets)
    app._reload_config()                     # settings saved during the run
    assert app.e_prompt.instate(["disabled"])
    finish(app)
    assert all(w.instate(["!disabled"]) for w in widgets) and app.e_prompt.instate(["readonly"])


def test_cancel_is_not_reported_as_done(window, tmp_path, monkeypatch):
    app = window(*media(tmp_path, "A.mp4"))
    raised = []
    monkeypatch.setattr(app, "_notify", lambda: raised.append(1))
    app.fake["seconds"] = 5
    app.start()
    app.cancel()
    finish(app)
    assert app.l_status.cget("text").startswith(i18n.T("main.cancelled", ok=0)) and not raised


def test_no_standby_during_any_run(window, tmp_path):
    app = window(*media(tmp_path, "A.mp4"))
    app.start()
    assert app.awake[-1] is True
    finish(app)
    assert app.awake[-1] is False


@pytest.mark.parametrize("event", ["tick removed", "file added"])
def test_shutdown_countdown_ends(window, tmp_path, event):
    a, b = media(tmp_path, "A.mp4", "B.mp4")
    app = window(a)
    app.v_shutdown.set(True)
    app.start()
    assert pump(app, lambda: app._shutdown_win)
    assert app.grab_current() is app._shutdown_win
    if event == "file added":
        app.add_files([b])
    else:
        app.c_shutdown.invoke()
    assert app._shutdown_win is None and app.v_shutdown.get() is (event == "file added")


# ─── DaVinci Resolve ──────────────────────────────────────────────────────────

def test_hand_over_button_and_track_language(window, tmp_path, monkeypatch):
    handed = []
    monkeypatch.setattr(wr, "hand_over", lambda job, out, lang, **k: handed.append((job.job_id, lang)) or wr.HandOver(
        out, "TR", 1, 0.0, 0.0, 0, 0, 0))
    app = window(make_job(tmp_path, "J1", language="tr"), make_job(tmp_path, "J2", language="de"),
                 Resolve={"countdown": 0})
    app.start()
    finish(app)
    for it in app.items.values():
        it["lang"] = "-"                     # lyrics: no detected language
    first = app.tree.get_children()[0]
    app.tree.selection_set(first)
    app._hand_over()
    assert handed == [("J1", "tr")] and app.b_resolve.cget("state") == "normal"
    app._hand_over()                         # the row of J1 is still selected
    assert handed == [("J1", "tr"), ("J2", "de")] and app.b_resolve.cget("state") == "disabled"
    app.ran.clear()
    app.start()
    assert app.ran == [] and app.boxes[-1][1] == i18n.T("resolve.err_gone")


@pytest.mark.parametrize("waiting", [True, False])
def test_closing_after_the_hand_over_waits_for_open_files(window, tmp_path, monkeypatch, waiting):
    closed = []
    monkeypatch.setattr(os, "_exit", lambda code: closed.append(code))
    app = window(make_job(tmp_path, "J1"), Resolve={"countdown": 0, "close_after": 1})
    app.start()
    finish(app)
    if waiting:
        app.add_files(media(tmp_path, "A.mp4"))
    monkeypatch.setattr(app, "iconify", lambda: closed.append("iconify"))
    monkeypatch.setattr(app, "destroy", lambda: None)
    app._close_now() if waiting else None
    for it in app.items.values():
        it["handed"] = bool(it.get("job"))
    app._close_now()
    assert closed == (["iconify", "iconify"] if waiting else [0])


def test_automatic_hand_over_leaves_the_window_down(window, tmp_path, monkeypatch):
    app = window(make_job(tmp_path, "J1"), Resolve={"countdown": 0, "auto_hand_over": 1})
    raised = []
    monkeypatch.setattr(app, "_notify", lambda: raised.append(1))
    app.start()
    assert pump(app, lambda: any(it.get("handed") for it in app.items.values()))
    assert not raised


def test_open_and_ready_jobs(window, tmp_path):
    app = window(*[make_job(tmp_path, n) for n in ("wait", "done", "handed", "gone")], *media(tmp_path, "A.mp4"),
                 Resolve={"countdown": 0})
    by_name = {it["path"].parent.name: it for it in app.items.values()}
    for name in ("done", "handed", "gone"):
        by_name[name].update(state="done", cues=5)
    by_name["handed"]["handed"] = True
    (tmp_path / "gone" / wr.JOB_FILE).unlink()
    open_jobs = [app.items[i]["path"].parent.name for i in app._open_jobs()]
    assert open_jobs == ["wait", "done"] and [app.items[i] for i in app._ready_jobs()] == [by_name["done"]]


def test_a_job_cancelled_in_resolve_leaves_the_queue(window, tmp_path):
    app = window(make_job(tmp_path, "J1"), Resolve={"countdown": 0})
    (tmp_path / "J1" / wr.JOB_FILE).unlink()
    assert pump(app, lambda: states(app) == ["cancel"])
    assert app.log_of().count("J1") <= 2


def test_a_running_job_cancelled_in_resolve_stops_and_the_next_file_runs(window, tmp_path):
    app = window(make_job(tmp_path, "J1"), *media(tmp_path, "A.mp4"), Resolve={"countdown": 0})
    app.fake["seconds"] = 0.5
    app.start()
    assert pump(app, lambda: names(app) == ["audio.wav"])
    (tmp_path / "J1" / wr.JOB_FILE).unlink()
    finish(app)
    assert states(app) == ["cancel", "done"] and names(app) == ["audio.wav", "A.mp4"]


@pytest.mark.parametrize("answer", [True, False])
@pytest.mark.parametrize("action", ["close", "remove", "clear"])
def test_open_jobs_are_released_only_after_a_question(window, tmp_path, monkeypatch, action, answer):
    app = window(make_job(tmp_path, "J1"), make_job(tmp_path, "J2"), Resolve={"countdown": 0})
    second = app.items[app.tree.get_children()[1]]
    second["handed"] = True
    asked, closed = [], []
    monkeypatch.setattr(wt.messagebox, "askyesno", lambda *a, **k: asked.append(a) or answer)
    monkeypatch.setattr(app, "destroy", lambda: closed.append(1))
    monkeypatch.setattr(os, "_exit", lambda code: None)
    app.tree.selection_set(app.tree.get_children())
    {"close": app._on_close, "remove": app._remove_selected, "clear": app._clear}[action]()
    reasons = [wr.read_kv(tmp_path / job / wr.PROGRESS_FILE).get("reason") for job in ("J1", "J2")]
    assert len(asked) == 1 and reasons == ["closed" if answer else None, None]
    assert bool(closed) is (action == "close" and answer)


@pytest.mark.parametrize("action", ["remove", "clear"])
def test_a_job_that_starts_behind_the_question_stays(window, tmp_path, monkeypatch, action):
    app = window(make_job(tmp_path, "J1"), Resolve={"countdown": 0})
    app.fake["seconds"] = 0.5
    app.tree.selection_set(app.tree.get_children())

    def ask(*a, **k):
        app.add_files([make_job(tmp_path, "J2")])
        app.start()
        return True
    monkeypatch.setattr(wt.messagebox, "askyesno", ask)
    {"remove": app._remove_selected, "clear": app._clear}[action]()
    assert len(app.items) == 2 and "closed" not in str(wr.read_kv(tmp_path / "J1" / wr.PROGRESS_FILE))
    finish(app)


def test_a_job_that_arrives_behind_the_question_stays(window, tmp_path, monkeypatch):
    app = window(make_job(tmp_path, "J1"), Resolve={"countdown": 0})
    monkeypatch.setattr(wt.messagebox, "askyesno", lambda *a, **k: bool(app.add_files([make_job(tmp_path, "J2")])))
    app._clear()
    assert [it["path"].parent.name for it in app.items.values()] == ["J2"]


def test_the_countdown_ends_with_its_only_job(window, tmp_path):
    app = window(make_job(tmp_path, "J1"), Resolve={"countdown": 10})
    (tmp_path / "J1" / wr.JOB_FILE).unlink()
    assert pump(app, lambda: states(app) == ["cancel"])
    assert app.countdown is None and app.l_status.cget("text") == wt.T("resolve.status_cancelled")


# ─── Without window ───────────────────────────────────────────────────────────

def test_console_takes_folders_and_writes_utf8(tmp_path, monkeypatch, capfdbinary):
    media(tmp_path / "in", "a.MXF", "b.mp4", "c.docx")
    ini = tmp_path / "t.ini"
    ini.write_text("[Menu]\ntimeout = 0\n", encoding="utf-8")
    ran = []
    monkeypatch.setattr(core.Engine, "process", lambda self, p, o: ran.append(p.name) or print("✓ →"))
    with open(tmp_path / "out.txt", "w", encoding="cp1252") as f:
        monkeypatch.setattr(sys, "stdout", f)
        assert wt.run_console(ini, [str(tmp_path / "in")]) == 0
        assert wt.run_console(ini, [str(tmp_path / "in" / "x.srt")]) == 1
    assert ran == ["a.MXF", "b.mp4"]
    assert "✓ →" in (tmp_path / "out.txt").read_text(encoding="utf-8")


def test_console_errors_open_no_dialog(tmp_path, monkeypatch):
    boxes = []
    monkeypatch.setattr(wt, "ERROR_LOG", tmp_path / "e.log")
    monkeypatch.setattr(wt.messagebox, "showerror", lambda *a: boxes.append(a))
    monkeypatch.setattr(sys, "argv", ["whisper_tool.py", "--nogui"])
    assert wt.crashed("boom") == 1 and not boxes
    assert (tmp_path / "e.log").read_text(encoding="utf-8") == "boom"
