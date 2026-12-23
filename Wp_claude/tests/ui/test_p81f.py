"""Package 81 F (owner 2026-12-23): the name of the release, "1.0 Demo" (in Russian), from ONE place
(wp/legal/build.json "release"): the title of the window, "About", the head of the log, the installer and its file
names, README. An empty "release" shows only the date; the inner version stays the date.
Run: python Wp_claude/tests/ui/test_p81f.py"""
import io
import json
import os
import shutil
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(HERE, "..", "core"))
from _runner import Suite  # noqa: E402

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
FONTS = os.path.join(os.environ.get("WINDIR", "C:\\Windows"), "Fonts")
if os.path.isdir(FONTS):
    os.environ.setdefault("QT_QPA_FONTDIR", FONTS)
try:
    from PySide6.QtWidgets import QApplication
except ImportError:
    print("test_p81f: SKIPPED (PySide6 is not installed: pip install PySide6); TOTAL 0")
    sys.exit(0)

from wp import version  # noqa: E402
from wp.app import about, report_log  # noqa: E402
from wp.app.session import Session  # noqa: E402
from wp.ui.about_dialog import open_about  # noqa: E402
from wp.ui.window import MainWindow  # noqa: E402

S = Suite("test_p81f")
app = QApplication.instance() or QApplication([])
NAME = "WipeFinder 1.0 \u0414\u0435\u043c\u043e"


def text(*parts):
    with io.open(os.path.join(ROOT, *parts), encoding="utf-8-sig") as f:
        return f.read()


def window():
    d = tempfile.mkdtemp(prefix="wp_p81f_")
    s = Session(os.path.join(d, "characters"), os.path.join(d, "settings"))
    w = MainWindow(s, quiet=True)
    w.set_setting("language", "ru")
    s.new("hero")
    w.files.open_name("hero")
    return s, w


def bare(build):
    """A copy of wp/legal with this build.json."""
    d = tempfile.mkdtemp(prefix="wp_p81f_legal_")
    folder = os.path.join(d, "legal")
    shutil.copytree(about.FOLDER, folder)
    with io.open(os.path.join(folder, "build.json"), "w", encoding="utf-8") as f:
        json.dump(build, f, ensure_ascii=False)
    return folder


@S.case("title", "package 81 F: the title of the window starts with the name of the release", True)
def _():
    s, w = window()
    w.update_title()
    return w.windowTitle().startswith(NAME + ": ")


@S.case("about", "package 81 F: \"About\" shows the name of the release and the date beside it", (NAME, True))
def _():
    s, w = window()
    head = [x.text() for x in open_about(w).head]
    return head[0], version.VERSION in head[1]


@S.case("log", "package 81 F: the head of the log says the name of the release and the date",
        "%s (%s)" % (NAME, version.VERSION))
def _():
    return report_log.Report()._head(())[0]


@S.case("one-place", "package 81 F: an empty \"release\" shows only the date: no name, no mark in file names",
        ("WipeFinder", "WipeFinder", ("", "")))
def _():
    folder = bare({"name": "WipeFinder", "release": "", "release_file": "1.0-Demo"})
    return about.app_name(folder), about.facts(folder)["name"], about.release(folder)


@S.case("installer", "package 81 F: the installer takes the name from the build tool: the list of installed programs and "
        "the file names; the version stays the date", (True, True, True, True, True, True))
def _():
    iss = text("Wp_claude", "tools", "installer", "wipefinder.iss")
    tool = text("Wp_claude", "tools", "build_exe.py")
    return ("AppVerName={#FullName}" in iss, "UninstallDisplayName={#FullName}" in iss,
            "OutputBaseFilename={#FileStem}-Setup-{#Version}" in iss,
            "OutputBaseFilename={#FileStem}-Update-{#Version}" in iss, "AppVersion={#Version}" in iss,
            "/DRelease=" in tool and "/DFileRelease=" in tool)


@S.case("readme", "package 81 F: README (the same text as the manual beside the program) says the same name and the "
        "file names of the two installers", (True, True, True))
def _():
    readme = text("README.md")
    name, mark = about.release()
    return (readme.startswith("# WipeFinder %s" % name), "WipeFinder-%s-Setup-" % mark in readme,
            "WipeFinder-%s-Update-" % mark in readme)


if __name__ == "__main__":
    sys.exit(S.run())
