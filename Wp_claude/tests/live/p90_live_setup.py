"""Package 90: the data folder of a random run with the real mouse, and the copy of the program that opens no browser.
Run: python p90_live_setup.py <empty folder> <hero of p90_heroes>        the folder: five characters, this one is opened
     python p90_live_setup.py --copy <folder of the built program> <new folder>      links and Roll20 lead nowhere there"""
import io
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, HERE)
CUTS = (("QDesktopServices.openUrl(", "bool("), ("def find(", "def find(*_a, **_k):\n    return []\n\n\ndef find_real("))
# The watch is a Python thread: faulthandler.dump_traceback_later reads the frames of a running thread without the lock and once
# brought the copy down by itself (2026-12-25 14:56, access violation in python312.dll, not in a thread of Python).
WATCH = """    import threading as _th
    import time as _t
    from PySide6.QtCore import QTimer as _T
    _out = open(os.path.join(os.path.expanduser("~"), "standing.txt"), "a", encoding="utf-8")     # the folder of the test
    import traceback as _tb
    _hook_was = sys.excepthook

    def _told(kind, value, tb):
        _out.write("ERROR " + "".join(_tb.format_exception(kind, value, tb)) + "\\n")
        _out.flush()
        _hook_was(kind, value, tb)
    sys.excepthook = _told
    _beat, _at = _T(win), [_t.time()]

    def _alive():
        if _t.time() - _at[0] > 2.0:
            _out.write("STOOD %.1f s until %s\\n\\n" % (_t.time() - _at[0], _t.strftime("%H:%M:%S")))
        _at[0] = _t.time()
    _beat.timeout.connect(_alive)
    _beat.start(250)
    _main = _th.get_ident()

    def _look():
        while True:
            _t.sleep(1.0)
            if _t.time() - _at[0] > 2.0:
                _out.write("STANDS\\n" + "".join(_tb.format_stack(sys._current_frames()[_main])) + "\\n")
                _out.flush()
    _th.Thread(target=_look, daemon=True).start()
"""
FILES = (("creation_basics.py", 0), ("menus.py", 0), ("org_cards.py", 0), ("rule_links_ui.py", 0))


def copy(built, to):
    shutil.copytree(built, to)
    jobs = [(("ui", n), i) for n, i in FILES] + [(("roll20", "browsers.py"), 1)]
    for part, i in jobs:                                   # the build holds .pyc only; a .py beside it is taken first
        path = os.path.join(to, "app", "wp", *part)
        with io.open(os.path.join(ROOT, "wp", *part), encoding="utf-8", newline="") as f:
            text = f.read()
        assert CUTS[i][0] in text, path
        with io.open(path, "w", encoding="utf-8", newline="") as f:
            f.write(text.replace(*CUTS[i]))
    with io.open(os.path.join(ROOT, "wp", "ui", "app.py"), encoding="utf-8") as f:      # a watch of the copy: where it stood still
        text = f.read()
    at = "    code = app.exec()"
    assert text.count(at) == 1
    with io.open(os.path.join(to, "app", "wp", "ui", "app.py"), "w", encoding="utf-8") as f:
        f.write(text.replace(at, WATCH + at))


def main(folder, hero):
    import p90_heroes
    from wp.app.session import Session
    p90_heroes.write(folder)
    s = Session(os.path.join(folder, "characters"), os.path.join(folder, "settings"))
    assert s.settings("settings_set", key="last_character", value=hero).ok


if __name__ == "__main__":
    copy(*sys.argv[2:4]) if sys.argv[1] == "--copy" else main(*sys.argv[1:3])
