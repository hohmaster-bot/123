"""Package 75 A through the window: every character has its own design; "Load the profile of a character" takes the design only.
Run: python Wp_claude/tests/ui/test_p75a.py (pictures: ui_shots/profiles_*.png)"""
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "core"))
from _runner import Suite  # noqa: E402

import _p74_kit as kit  # noqa: E402

from wp.app import quick_cells as qc  # noqa: E402

S = Suite("test_p75a")


def two(tag, source=kit.mk.PATH):
    """Klementin and a second character file (the same sheet under another name)."""
    s, w, p = kit.hero(tag, source=source)
    shutil.copy(kit.mk.PATH, os.path.join(s.characters_dir, "second.json"))
    return s, w


def panel(w):
    return w.blocks["quick_access"].panel


def shown(w):
    return len([c for c in panel(w).cells if c.isVisibleTo(panel(w))]), w.blocks["resources"].rows["hp"].tube.bar_height, \
        tuple(c.get("id", "") for c in panel(w).data["layout"] if c)


def _own():
    s, w = two("own")
    w.files.open_name("second")                # both have their profiles now
    w.files.open_name("clementine")
    w.actions["editor"].trigger()
    kit.put(panel(w), 0, qc.COMMAND, "undo")
    w.session_settings("profile_set", mode="classic", pid=s.profile("classic")["id"],
                       **qc.size_fields(s, 12, 6))
    w.set_setting("resource_size", dict(s.setting("resource_size"), hp=[240, 32]))
    kit.settle()
    first = shown(w)
    w.files.open_name("second")
    kit.settle()
    second = shown(w)
    w.files.open_name("clementine")
    kit.settle()
    return first, second, shown(w) == first


S.case("a-own", "the sizes and the cells set for Klementin (12 cells, HP 32 px) do not come to the second character (8 cells, 20 px)",
       ((12, 32, ("undo",)), (8, 20, ()), True))(_own)


def _load():
    s, w = two("load")
    w.actions["editor"].trigger()
    kit.put(panel(w), 0, qc.COMMAND, "undo")
    w.session_settings("profile_set", mode="classic", pid=s.profile("classic")["id"], **qc.size_fields(s, 12, 6))
    w.choose_theme("light")
    w.files.open_name("second")
    w.choose_theme("dark")
    before = s.character
    w.answer_choice = "clementine"
    w.actions["design_load"].trigger()
    kit.settle()
    n, _hp, cells = shown(w)
    w.grab().save(os.path.join(kit.SHOTS, "profiles_loaded_light.png"))
    return n, cells, s.setting("theme"), s.character == before, w.theme()["id"]


S.case("a-load", "View > Load the profile of a character: 12 cells and the light theme come, the cell with a thing does not, the "
       "character is untouched", (12, (), "light", True, "light"))(_load)


def _dialog():
    s, w = two("dialog")
    w.files.open_name("second")
    w.actions["designs"].trigger()
    d = w.designs_dialog
    out = [d.list.count()]
    w.answer_text = "Big"
    d.buttons["copy"].click()
    names = [d.list.item(i).text() for i in range(d.list.count())]
    d.list.setCurrentRow(2)
    d.buttons["choose"].click()
    out += [s.app.design, d.buttons["choose"].isEnabled()]
    d.buttons["delete"].click()
    out.append(bool(d.message.text()))                     # refused: the open character uses it
    w.answer_text = "Huge"
    d.buttons["rename"].click()
    out.append("Huge" in d.list.item(2).text())
    d.list.setCurrentRow(1)
    d.buttons["delete"].click()
    kit.settle()
    d.show()
    d.resize(560, 360)
    kit.settle()
    d.grab().save(os.path.join(kit.SHOTS, "profiles_dialog_dark.png"))
    d.close()
    return tuple(out + [d.list.count(), len(names)])


S.case("a-dialog", "the dialog: 2 profiles, a copy = 3, chosen, a used one is not deleted, renamed, the free one deleted",
       (2, "big", False, True, True, 2, 3))(_dialog)


def _settings():
    s, w = two("settings")
    from wp.ui import page_window
    page_window.open_page(w, "settings")
    page = w.page_windows["settings"].page if hasattr(w.page_windows["settings"], "page") else None
    b = (page or w.page_windows["settings"]).w["designs"]
    b.click()
    return b.text() != "settings_tab.designs_button", w.designs_dialog.list.count()


S.case("a-settings", "Settings > Look has the button of the profiles", (True, 1))(_settings)


def _old_save():
    s, w = two("old", os.path.join(kit.CHARS, "clementine_before_68.json"))
    return s.character is not None, s.app.owner, len(s.app.designs)


S.case("a-old", "the old save opens and has its own profile", (True, "clementine", 1))(_old_save)

if __name__ == "__main__":
    code = S.run()
    shutil.rmtree(kit.TMP, ignore_errors=True)
    sys.exit(code)
