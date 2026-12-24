"""Package 87A2 E1 through the window: the settings files of the released versions, of November, and today's file with every
second field broken. The program starts, every section of "Settings" opens and saves, every wheel opens, Lite opens; no error is
said. Each file in a process of its own. Every field alone, without windows: core/test_p87e_settings.py; taken out, with
windows: test_p87r.py. Run: python Wp_claude/tests/ui/test_p87e_windows.py"""
import glob
import io
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "core"))
from _runner import Suite  # noqa: E402

S = Suite("test_p87e_windows")
PART = "--part"
SAMPLES = os.path.join(HERE, "..", "samples_settings")
NAMES = sorted(os.path.splitext(os.path.basename(p))[0] for p in glob.glob(os.path.join(SAMPLES, "*.json")))
BROKEN = ("broken-0", "broken-1")


def text_of(name):
    """The file; broken-n: every second field of today's values and profiles has a value it cannot have."""
    with io.open(os.path.join(SAMPLES, (NAMES[-2] if name in BROKEN else name) + ".json"), encoding="utf-8") as f:
        data = json.load(f)
    if name in BROKEN:
        from wp.settings import schema as sch
        n = BROKEN.index(name)
        data["values"] = {k: v for i, (k, v) in enumerate((k, {"no": -1}) for k in sch.keys_of("app")) if i % 2 == n}
        for mode, rows in data["profiles"].items():
            for i, k in enumerate(sorted(rows[0])):
                if i % 2 == n:
                    rows[0][k] = 10 ** 9
    return json.dumps(data)


def part(name):
    from PySide6.QtCore import QPoint
    from _p75_kit import lite, settle
    from wp.app.session import Session
    from wp.settings import radial_menus as rm
    from wp.settings import store as st
    from wp.ui import lite_mode, radial_window
    from wp.ui.page_window import open_page
    from wp.ui.tab_settings import SECTIONS
    from wp.ui.window import MainWindow
    s0, w0, _m = lite("e-" + name.replace(".", ""), enter=False)
    w0.close()
    with io.open(os.path.join(s0.user_dir, st.FILE), "w", encoding="utf-8") as f:
        f.write(text_of(name))
    bad = []
    sys.excepthook = lambda k, v, _tb: bad.append("%s: %s" % (k.__name__, v))
    s = Session(s0.characters_dir, s0.user_dir)
    w = MainWindow(s, quiet=True, system_dark=True)
    w.files.open_name("clementine")
    w.show()
    page = open_page(w, "settings").page
    for i in range(page.sections.count()):
        page.sections.setCurrentRow(i)
        settle(1)
    scale = 1.0 if s.setting("ui_scale") != 1.0 else 1.25
    w.set_setting("ui_scale", scale)
    saved = st.load(s0.user_dir)
    if st.get(saved, "ui_scale") != scale:
        bad.append("not saved")
    wheels = 0
    for m in rm.kept(st.profile(s.app, "classic")):
        got = radial_window.open_menu(w, m["id"], at=QPoint(683, 384))
        settle(1)
        wheels += w.radial is not None or got is not None
        if w.radial is not None:
            w.radial.close()
    w.actions["lite"].trigger()
    settle(1)
    if not lite_mode.of(w).on:
        bad.append("Lite did not open")
    bad += [m for m in w.messages if "Error" in m]
    return bad, wheels > 0


@S.case("files", "eight files of before and two broken ones: everything opens, a change is saved, nothing is said",
        (10, []))
def _():
    names = tuple(NAMES) + BROKEN
    runs = [(n, subprocess.Popen([sys.executable, os.path.abspath(__file__), PART, n], stdout=subprocess.PIPE,
                                 stderr=subprocess.PIPE)) for n in names]
    out = []
    for n, r in runs:
        said, err = r.communicate()
        lines = said.decode("ascii", "replace").strip().splitlines()
        got = json.loads(lines[-1]) if lines and lines[-1].startswith("[") else [err.decode("ascii", "replace")[-300:], False]
        if got != [[], True]:
            out.append((n, got))
    return len(names), out


if __name__ == "__main__":
    if PART in sys.argv:
        sys.path.insert(0, os.path.join(HERE, "..", "..", ".."))
        print(json.dumps(part(sys.argv[-1])))
        sys.exit(0)
    sys.exit(S.run())
