"""Package 80 part C: the installer script against the program: the names it sorts data by are the program's own, the
update takes only our code and data, the data folder is never installed or deleted by an update.
Run: python Wp_claude/tests/storage/test_p80_installer.py"""
import io
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "core"))
from _runner import Suite  # noqa: E402

from wp.app import paths, upkeep  # noqa: E402
from wp.settings import images, store  # noqa: E402
from wp.theme import themes  # noqa: E402
from wp.ui import app as program  # noqa: E402
from wp.ui.shell_data import SHELL  # noqa: E402

S = Suite("test_p80_installer")
TOOLS = os.path.join(ROOT, "Wp_claude", "tools")


def script():
    with io.open(os.path.join(TOOLS, "installer", "wipefinder.iss"), encoding="ascii") as f:
        return f.read()


def part(text, start, end):
    return text[text.index(start):text.index(end, text.index(start))]


@S.case("names", "what is kept or removed is named as the program names it: characters; the settings file, the themes, "
        "the images; the own catalogs folder; the backups", ([True] * 3, [True] * 2, True, True))
def _():
    cut = part(script(), "procedure Cut(", "procedure RemoveData(")
    ui = part(cut, "if not KeepUi then", "if not KeepCat then")
    own = cut[cut.index("if not KeepCat then"):]
    chars = part(cut, "if not KeepChars then", "if not KeepUi then")
    return ([x in ui for x in (store.FILE, themes.KIND + ".json", "'\\" + images.FOLDER + "'")],
            ["\\" + SHELL["characters_folder"] in chars, "\\catalogs" in own],
            "\\" + SHELL["settings_folder"] in cut, upkeep.PREFIX in script())


@S.case("mutex-and-data", "the installer waits for the program's mutex; the installer takes no data folder, the update "
        "only app/ and the exe; nothing of data\\ is deleted while installing", (True, True, ["app\\*", "WipeFinder.exe",
        "*.txt"], False))
def _():
    text = script()
    files = part(text, "[Files]", "[Icons]") if "[Icons]" in text else part(text, "[Files]", "[Run]")
    update = part(files, "#ifdef Update", "#else")
    full = part(files, "#else", "#endif")
    taken = re.findall(r'Source: "\{#Source\}\\([^"]+)"', update)
    deleted = part(text, "[InstallDelete]", "[Files]")
    return ("AppMutex=" + program.MUTEX in text, 'Excludes: "\\' + paths.INSTALLED + '"' in full, taken,
            "data" in deleted.replace("; files of the old version that are gone are removed; data\\ is never touched", ""))


@S.case("silent-keeps", "a silent removing keeps everything; the choice is all ticked at first", (True, True))
def _():
    init = part(script(), "function InitializeUninstall(", "{ the data of one data folder")
    return (all("Keep%s := True;" % x in init for x in ("Chars", "Ui", "Cat")),
            "not UninstallSilent()" in init)


if __name__ == "__main__":
    sys.exit(S.run())
