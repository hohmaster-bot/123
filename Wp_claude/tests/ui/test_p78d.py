"""Package 78 part D (window "Characters"): list, open, rename, copy, delete into the trash, backup by hand, back from
a backup of a date - all through the window; refusals in words. Run: python Wp_claude/tests/ui/test_p78d.py"""
import os
import sys
from dataclasses import replace

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "core"))
from _runner import Suite  # noqa: E402

import _p74_kit as kit  # noqa: E402

from wp.app import files  # noqa: E402
from wp.app.session import Session  # noqa: E402
from wp.model import factory  # noqa: E402
from wp.storage import character_io as cio  # noqa: E402
from wp.ui.window import MainWindow  # noqa: E402

S = Suite("test_p78d")
ANNA = "\u0410\u043d\u043d\u0430"        # "Anna"
BORIS = "\u0411\u043e\u0440\u0438\u0441"  # "Boris"
VERA = "\u0412\u0435\u0440\u0430"        # "Vera"


def window(tag, *names):
    """Characters `names` in their own folder; the last one is open."""
    s = Session(os.path.join(kit.TMP, tag, "characters"), os.path.join(kit.TMP, tag, "settings"))
    w = MainWindow(s, quiet=True, system_dark=True)
    w.set_setting("language", "ru")
    w.set_setting("hints_off", True)
    for n in names:
        s.new(n, replace(factory.new_character(), training=100, name=n))
    w.set_setting("last_character", names[-1])
    w.character_changed()
    w.resize(1366, 768)
    w.show()
    kit.settle()
    return s, w


def dialog(w):
    w.actions["characters"].trigger()
    kit.settle()
    return w.characters_dialog


def stored(s, name):
    return cio.load(files.path_of(s.characters_dir, name))


@S.case("list", "the menu entry opens the list: both names, the open one marked, a date in every row",
        ((ANNA, BORIS), (False, True), (True, True), True))
def _():
    s, w = window("list", ANNA, BORIS)
    d = dialog(w)
    texts = tuple(d.table.item(r, 0).text() for r in range(d.table.rowCount()))
    return (tuple(r.name for r in d.rows), tuple(r.open for r in d.rows), tuple(bool(r.changed) for r in d.rows),
            BORIS in texts[1] and texts[1] != BORIS and texts[0] == ANNA)


@S.case("open", "\"Open\" opens the chosen one and remembers it", (ANNA, ANNA))
def _():
    s, w = window("open", ANNA, BORIS)
    d = dialog(w)
    d.select(ANNA)
    d.buttons["open"].click()
    kit.settle()
    return s.name, s.setting("last_character")


@S.case("rename", "rename the open one: it stays open, the file and the name inside follow, last_character too",
        ((VERA, VERA, VERA, VERA), (ANNA, VERA), False))
def _():
    s, w = window("rename", ANNA, BORIS)
    d = dialog(w)
    d.select(BORIS)
    w.answer_text = VERA
    d.buttons["rename"].click()
    kit.settle()
    return ((s.name, s.character.name, stored(s, VERA).name, s.setting("last_character")), s.list_characters(),
            os.path.exists(files.path_of(s.characters_dir, BORIS)))


@S.case("copy", "copy: a second file with the same numbers under the new name; the open one stays open",
        ((ANNA, BORIS, VERA), 100, VERA, BORIS))
def _():
    s, w = window("copy", ANNA, BORIS)
    d = dialog(w)
    d.select(ANNA)
    w.answer_text = VERA
    d.buttons["copy"].click()
    kit.settle()
    return tuple(sorted(s.list_characters())), stored(s, VERA).training, stored(s, VERA).name, s.name


@S.case("delete", "delete the open one: asked, moved to the trash, another one opens; \"no\" keeps it",
        ((ANNA, BORIS), (ANNA,), 1, ANNA, True))
def _():
    s, w = window("delete", ANNA, BORIS)
    d = dialog(w)
    d.select(BORIS)
    w.answer = False
    d.buttons["delete"].click()
    kept = s.list_characters()
    w.answer = True
    d.buttons["delete"].click()
    kit.settle()
    trash = os.listdir(os.path.join(s.characters_dir, files.TRASH))
    return (kept, s.list_characters(), sum(1 for f in trash if f.startswith(BORIS) and f.endswith(".json")), s.name,
            any(BORIS in m for m in w.messages))


@S.case("delete-last", "the only character deleted: the start of the program (a demo character) opens", (False, True, True))
def _():
    s, w = window("last", ANNA)
    d = dialog(w)
    d.select(ANNA)
    w.answer = True
    d.buttons["delete"].click()
    kit.settle()
    return ANNA in s.list_characters(), s.character is not None, len(s.list_characters()) == 1


@S.case("backup", "a backup by hand, a change, back from the copy of that date: the old number; the state before the "
        "return is a copy too", (100, 2, (100, 105)))
def _():
    s, w = window("backup", ANNA)
    d = dialog(w)
    d.select(ANNA)
    d.buttons["backup"].click()
    assert s.dispatch("edit_sheet", training=105).ok, "change"
    s.save()
    d.fill()
    d.select(ANNA)
    d.buttons["restore"].click()
    b = w.backups_dialog
    b.list.setCurrentRow(next(i for i, c in enumerate(b.copies) if cio.load(c.path).training == 100))
    b.ok_button.click()
    kit.settle()
    kept = {cio.load(p).training for p in files.backups_of(s.characters_dir, ANNA, s._sub())}
    return s.character.training, len(kept), tuple(sorted(kept))


@S.case("refused", "a taken name and a bad name: a message in Russian, nothing changes", (True, True, (ANNA, BORIS)))
def _():
    s, w = window("refused", ANNA, BORIS)
    d = dialog(w)
    d.select(ANNA)
    n = len(w.messages)
    w.answer_text = BORIS
    d.buttons["rename"].click()
    taken = any(BORIS in m and "\u0443\u0436\u0435" in m for m in w.messages[n:])
    d.select(ANNA)
    n = len(w.messages)
    w.answer_text = "a/b"
    d.buttons["copy"].click()
    bad = any("a/b" in m for m in w.messages[n:])
    return taken, bad, tuple(sorted(s.list_characters()))


if __name__ == "__main__":
    sys.exit(S.run())
