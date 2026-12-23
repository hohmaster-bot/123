"""Package 78 part E: Help > About and authors through the window, and the files of wp/legal/ (the OGL 1.0a with its
section 15, the LGPL / GPL / PSF texts, the authors file the owner edits). Run: python Wp_claude/tests/ui/test_p78e.py"""
import json
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "core"))
from _runner import Suite  # noqa: E402

import _p74_kit as kit  # noqa: E402

from wp import version
from wp.app import about  # noqa: E402
from wp.app.session import Session  # noqa: E402
from wp.ui.window import MainWindow  # noqa: E402

S = Suite("test_p78e")
TEAM = "WipeFinder Team"
# "Otdel'noe spasibo: Anko, Skrejet, Hasard" (owner text, package 78)
THANKS = ("\u041e\u0442\u0434\u0435\u043b\u044c\u043d\u043e\u0435 \u0441\u043f\u0430\u0441\u0438\u0431\u043e: "
          "Anko, Skrejet, Hasard")


def window(tag):
    s = Session(os.path.join(kit.TMP, tag, "characters"), os.path.join(kit.TMP, tag, "settings"))
    w = MainWindow(s, quiet=True, system_dark=True)
    w.set_setting("language", "ru")
    w.resize(1366, 768)
    w.show()
    kit.settle()
    return w


@S.case("menu", "Help > About opens without a character: name, date, both author lines, the Claude line", True)
def _():
    w = window("menu")
    w.actions["about"].trigger()
    kit.settle()
    d = w.about_dialog
    lines = [x.text() for x in d.head]
    return (w.actions["about"].isEnabled() and lines[0] == about.app_name() and version.VERSION in lines[1]         # package 80: the one place
            and lines[2:4] == [TEAM, THANKS] and "Claude" in lines[4] and len(lines) == 5)


@S.case("tabs", "a tab for every license text and the data sources, none empty", (7, True))        # +CC BY, package 79b
def _():
    w = window("tabs")
    w.actions["about"].trigger()
    d = w.about_dialog
    return d.tabs.count(), all(len(b.toPlainText()) > 500 for b in d.texts.values())


@S.case("ogl", "the OGL: the 14 clauses, section 15 with the System Reference Document and the Core Rulebook",
        (True, True, True, True))
def _():
    t = about.read("OGL.txt")
    body, _sep, last = t.partition("\n15. COPYRIGHT NOTICE\n")
    return ("OPEN GAME LICENSE Version 1.0a" in body and all("\n%d. " % n in body for n in range(1, 15)),
            last.startswith("Open Game License v 1.0a Copyright 2000, Wizards of the Coast, Inc."),
            "System Reference Document Copyright 2000-2003, Wizards of the Coast, Inc." in last,
            "Pathfinder Roleplaying Game Core Rulebook" in last)


@S.case("third", "the third-party list names PySide6, Qt and Python with links; LGPL, GPL and PSF are beside it",
        (True, True, True, True))
def _():
    t = about.read("THIRD_PARTY.txt")
    return (all(x in t for x in ("PySide6", "Qt ", "Python", "https://pyside.org", "https://www.python.org")),
            "GNU LESSER GENERAL PUBLIC LICENSE" in about.read("LGPL-3.0.txt"),
            "GNU GENERAL PUBLIC LICENSE" in about.read("GPL-3.0.txt"),
            "PYTHON SOFTWARE FOUNDATION LICENSE" in about.read("PSF.txt"))


@S.case("edit", "the owner's authors file is what is shown; a broken or missing file gives empty lines, not an error",
        (("A", "B"), (), ""))
def _():
    folder = os.path.join(kit.TMP, "legal")
    shutil.copytree(about.FOLDER, folder)
    with open(os.path.join(folder, "authors.json"), "w", encoding="utf-8") as f:
        json.dump({"lines": ["A", "B"]}, f)
    mine = about.facts(folder)["authors"]
    with open(os.path.join(folder, "authors.json"), "w", encoding="utf-8") as f:
        f.write("{broken")
    os.remove(os.path.join(folder, "OGL.txt"))
    return mine, about.facts(folder)["authors"], dict(about.facts(folder)["texts"])["ogl"]


if __name__ == "__main__":
    sys.exit(S.run())
