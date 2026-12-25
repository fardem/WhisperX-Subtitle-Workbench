"""Settings and comparison dialog in a real window; skipped without a display."""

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
    assert dlg.winfo_rooty() + dlg.winfo_height() <= dlg.winfo_screenheight() - 40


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
    monkeypatch.setattr(label, "winfo_pointerx", lambda: 2351)
    monkeypatch.setattr(label, "winfo_pointery", lambda: 300)
    for name, value in (("winfo_vrootwidth", 3840), ("winfo_vrootheight", 1080), ("winfo_vrootx", 0),
                        ("winfo_vrooty", 0), ("winfo_screenwidth", 1920), ("winfo_screenheight", 1080)):
        monkeypatch.setattr(tk.Toplevel, name, lambda self, v=value: v)
    tip = wt.Tooltip(label, "text")
    places = []
    monkeypatch.setattr(tk.Toplevel, "geometry", lambda self, g=None: places.append(g))
    tip._show()
    assert places == ["+2367+320"]
