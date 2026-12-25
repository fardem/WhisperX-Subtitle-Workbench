"""Settings and comparison dialog in a real window; skipped without a display."""

import re
import shutil

import pytest

import wt_core as core
from helpers import ROOT

wt = pytest.importorskip("whisper_tool")
tk = pytest.importorskip("tkinter")


@pytest.fixture
def app(tmp_path):
    try:
        root = tk.Tk()
    except tk.TclError:
        pytest.skip("no display")
    root.ini_path = tmp_path / "whisper_tool.ini"
    shutil.copy(ROOT / "whisper_tool.example.ini", root.ini_path)
    root.cfg, root.scale = core.Config(root.ini_path), 1.0
    root.geometry("800x600+20+20")
    root.update()
    yield root
    root.destroy()


def off(widget):
    return widget.instate(["disabled"])


def test_gap_rows_are_grey_without_the_gap_check(app):
    dlg = wt.SettingsDialog(app)
    rows = [dlg.spins[str(dlg.vars[("Gaps", k)])] for k in ("min_length", "margin_db")]
    dlg.vars[("Gaps", "enabled")].set(False)
    assert all(map(off, rows))
    dlg.vars[("Gaps", "enabled")].set(True)
    assert not any(map(off, rows))


@pytest.mark.parametrize("key", sorted(wt.SettingsDialog.NUMERIC))
def test_wrong_number_opens_its_tab(app, monkeypatch, key):
    if key[0] == "Resolve" and wt.wt_resolve is None:
        pytest.skip("no plugin")
    shown = []
    monkeypatch.setattr(wt.messagebox, "showerror", lambda *a, **k: shown.append(a))
    dlg = wt.SettingsDialog(app)
    var = dlg.vars[key]
    if isinstance(var, wt.SwitchVar):
        var.on.set(True)
        var = var.value
    var.set("abc")
    dlg.update()
    dlg._save()
    dlg.update()
    field = dlg.spins[str(var)]
    assert len(shown) == 1 and str(field).startswith(dlg.nb.select() + ".")
    assert dlg.focus_lastfor() is field


def test_long_prompt_warns_beside_the_language(app):
    dlg = wt.SettingsDialog(app)
    dlg.t_prompt.insert("1.0", "wort " * 200)
    dlg._prompt_info()
    assert str(dlg.l_pinfo.cget("foreground")) == wt.ORANGE


def test_dialog_ends_above_the_taskbar(app):
    app.geometry(f"800x600+20+{app.winfo_screenheight() - 200}")
    app.update()
    dlg = wt.SettingsDialog(app)
    dlg.update()
    assert dlg.winfo_rooty() + dlg.winfo_height() <= wt.monitor_area(dlg, 30, 30)[3]


@pytest.mark.parametrize("make", [wt.SettingsDialog, wt.CompareDialog])
def test_escape_closes(app, make):
    dlg = make(app)
    dlg.focus_force()
    dlg.update()
    dlg.event_generate("<Escape>")
    app.update()
    assert not dlg.winfo_exists()


def test_second_return_does_not_start_a_second_comparison(app, tmp_path, monkeypatch):
    srt = tmp_path / "a.srt"
    srt.write_text("1\n00:00:00,000 --> 00:00:01,000\nHallo\n", encoding="utf-8")
    started = []
    monkeypatch.setattr(wt.threading, "Thread", lambda **k: type("T", (), {"start": lambda s: started.append(1)})())
    dlg = wt.CompareDialog(app, a=str(srt), b=str(srt))
    dlg._run()
    dlg._run()
    assert started == [1]


def test_tooltip_stays_on_the_monitor_of_the_mouse(app, monkeypatch):
    """Second monitor on the right: the primary one is 1920 wide, all of them 3840."""
    label = tk.Label(app)
    monkeypatch.setattr(label, "winfo_pointerxy", lambda: (2351, 300))
    monkeypatch.setattr(wt, "monitor_area", lambda w, x, y: (1920, 0, 3840, 1040) if x >= 1920 else (0, 0, 1920, 1040))
    tip = wt.Tooltip(label, "text")
    places = []
    monkeypatch.setattr(tk.Toplevel, "geometry", lambda self, g=None: places.append(g))
    tip._show()
    assert places == ["+2367+320"]


def test_window_places_use_the_monitor_not_the_whole_desktop(app, monkeypatch):
    """A taller second monitor on the right; the primary one ends at 1920 × 1040 above the taskbar."""
    asked = []
    monkeypatch.setattr(wt, "monitor_area", lambda w, x, y: asked.append((x, y)) or (0, 0, 1920, 1040))
    label, places = tk.Label(app), []
    monkeypatch.setattr(label, "winfo_pointerxy", lambda: (1800, 1000))
    monkeypatch.setattr(tk.Toplevel, "winfo_reqwidth", lambda self: 478)
    monkeypatch.setattr(tk.Toplevel, "winfo_reqheight", lambda self: 124)
    monkeypatch.setattr(tk.Toplevel, "geometry", lambda self, g=None: places.append(g))
    wt.Tooltip(label, "text")._show()
    assert asked == [(1800, 1000)] and places == ["+1434+864"]
    monkeypatch.setattr(app, "winfo_rooty", lambda: 900)
    wt.SettingsDialog(app)
    height, y = map(int, re.match(r"\d+x(\d+)\+\d+\+(\d+)", places[-1]).groups())
    assert y + height <= 1040 - int(40 * app.scale)
