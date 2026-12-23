"""Package 76 C (owner, Q516: "the classic look by default; if there are saved ones or looks of other characters, offer them"):
Character > New character through the window (wp/ui/new_character.py).
Run: python Wp_claude/tests/ui/test_p76c.py (picture: ui_shots/new_character_light.png)"""
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "core"))
from _runner import Suite  # noqa: E402

import _p74_kit as kit  # noqa: E402

from wp.app import quick_cells as qc  # noqa: E402

S = Suite("test_p76c")


def own_look(tag):
    """Klementin with a look of its own: 12 cells, HP 32 px, the light theme, a thing in a cell."""
    s, w, p = kit.hero(tag)
    w.actions["editor"].trigger()
    kit.put(p, 0, qc.COMMAND, "undo")
    w.session_settings("profile_set", mode="classic", pid=s.profile("classic")["id"], **qc.size_fields(s, 12, 6))
    w.set_setting("resource_size", dict(s.setting("resource_size"), hp=[240, 32]))
    w.choose_theme("light")
    w.actions["editor"].trigger()
    return s, w


def look(s):
    p = s.profile("classic")
    return p["quick_cells"], s.setting("resource_size")["hp"][1], len([c for c in p.get("quick_layout", ()) if c])


def new(w, name, row=""):
    w.answer_text, w.answer_look = name, row
    w.files.new_character()      # package 82: the short way is the button "Empty character" of the creation window
    kit.settle()


@S.case("shipped", "a new character starts with the look of the program: 8 cells, HP 20 px, no cells filled; Klementin keeps hers",
        ((8, 20, 0), (12, 32, 1), True))
def _():
    s, w = own_look("shipped")
    new(w, "New")
    first, theme = look(s), s.setting("theme")
    w.files.open_name("clementine")
    return first, look(s), theme != "light"


@S.case("offered", "the window offers the look of the program (chosen), of every character and the saved ones; the look of Klementin "
        "comes as a copy without the things", (["shipped", "clementine", "Big"], 0, (12, 32, 0), (12, 32, 1), True))
def _():
    s, w = own_look("offered")
    w.session_settings("design_copy", name="Big")
    from wp.ui.new_character import NewCharacter
    dlg = NewCharacter(w)
    rows = [dlg.look.itemText(i) for i in range(dlg.look.count())]
    chosen = dlg.look.currentIndex()
    dlg.name.setText("Rahim")
    dlg.show()
    kit.settle()
    dlg.grab().save(os.path.join(kit.SHOTS, "new_character_light.png"))
    dlg.close()
    names = ["shipped" if t == w.tr("designs.shipped") else t.split(" ")[0] for t in rows]
    new(w, "Copy", rows[1])
    mine = look(s)
    w.set_setting("resource_size", dict(s.setting("resource_size"), hp=[240, 25]))
    w.files.open_name("clementine")
    return names, chosen, mine, look(s), len({o["design"] for o in s.app.owners.values()}) == len(s.app.owners)


@S.case("first", "the first character of the program: nothing to choose, only the name is asked", (False, None, True))
def _():
    from wp.app.session import Session
    from wp.ui.new_character import NewCharacter
    from wp.ui.window import MainWindow
    s = Session(os.path.join(kit.TMP, "first", "characters"), os.path.join(kit.TMP, "first", "settings"))
    w = MainWindow(s, quiet=True, system_dark=True)
    dlg = NewCharacter(w)
    offers, value = dlg.offers, dlg.values()[1]
    new(w, "One")
    return offers, value, s.name == "One"


if __name__ == "__main__":
    code = S.run()
    shutil.rmtree(kit.TMP, ignore_errors=True)
    sys.exit(code)
