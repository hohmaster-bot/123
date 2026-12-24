"""Package 80 part A through the program: the start offers the data of an earlier version once, a folder that cannot be
written gives a message and nothing else, Help > Open the program folder, the log at an unexpected error and at closing.
Run: python Wp_claude/tests/ui/test_p80c.py"""
import glob
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "core"))
from _runner import Suite  # noqa: E402

import _p74_kit as kit  # noqa: E402

from wp.app import paths, report_log  # noqa: E402
from wp.ui import app as program  # noqa: E402

S = Suite("test_p80c")


def said(answer=True):
    seen = []

    def say(text, question=False):
        seen.append((question, text))
        return answer
    return seen, say


@S.case("words-before-window", "a question before there is a window has the Russian words of Qt on its buttons",
        ("&\u0414\u0430", True))
def _():
    from PySide6.QtCore import QCoreApplication
    from PySide6.QtWidgets import QMessageBox
    was = QMessageBox.exec
    asked = []
    QMessageBox.exec = lambda box: asked.append(box.text()) or QMessageBox.Yes      # package 87A: a box of its own
    try:
        yes = program._say("x", True)
    finally:
        QMessageBox.exec = was
    return QCoreApplication.translate("QPlatformTheme", "&Yes"), yes and asked == ["x"]


@S.case("start-old-data", "the first start of the built program offers the characters of an earlier version; yes = a "
        "copy; the next start asks nothing", (True, [True], True, []))
def _():
    base = os.path.join(kit.TMP, "start", "game", "data")
    home = os.path.join(kit.TMP, "start", "home")
    os.makedirs(os.path.join(home, "WipeFinder", "characters"))
    with open(os.path.join(home, "WipeFinder", "characters", "Old.json"), "w") as f:
        f.write("{}")
    was = paths.installed
    paths.installed = lambda: True
    try:
        seen, say = said()
        first = program.prepare(base, say, home)
        copied = os.path.exists(os.path.join(base, "characters", "Old.json"))
        again, say2 = said()
        program.prepare(base, say2, home)
    finally:
        paths.installed = was
    return first, [q for q, _t in seen], copied, [t for _q, t in again]


@S.case("readonly", "a data folder that cannot be written: a clear message with the folder, the program does not start",
        (False, True, False))
def _():
    blocked = os.path.join(kit.TMP, "readonly_file")
    with open(blocked, "w") as f:
        f.write("x")
    base = os.path.join(blocked, "data")
    seen, say = said()
    ok = program.prepare(base, say)
    return ok, len(seen) == 1 and base in seen[0][1] and "E:\\Games" in seen[0][1], os.path.isdir(base)


@S.case("program-folder", "Help > Open the program folder: the folder that holds the data", (True, True))
def _():
    s, w, _panel = kit.hero("folder")
    w.actions["program_folder"].trigger()
    return w.opened_folder == os.path.dirname(s.user_dir), w.actions["program_folder"] in w.menus["help"].actions()


@S.case("log", "an unexpected error writes the log at once with its place; closing adds the refusals and the journal",
        (True, True, True, True))
def _():
    s, w, _panel = kit.hero("log")
    base = os.path.join(kit.TMP, "log", "data")
    report = report_log.Report(program._roots(base))
    report.watch(s)
    hook = program._hook(w, report, base, kit.QAPP)
    s.dispatch("set_character_name", name="Logged")
    s.dispatch("cast_spell", spid="nothing")
    try:
        kit.mk.no_such_thing
    except AttributeError as e:
        hook(type(e), e, e.__traceback__)
    path = glob.glob(os.path.join(base, "log", "WipeFinder-*.log"))[0]
    with open(path, encoding="utf-8") as f:
        first = f.read()
    program.write_log(kit.QAPP, w, report, base)
    with open(path, encoding="utf-8") as f:
        whole = f.read()
    return ("test_p80c.py" in first and "AttributeError" in first, "refused: cast_spell" in first,
            "set_character_name" in whole, len(whole) > len(first) and "screen:" in whole)


if __name__ == "__main__":
    sys.exit(S.run())
