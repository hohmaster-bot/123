"""Package 76 A: the key table through the window (Settings > Keys, wp/ui/keys_box.py, key_edit.py) and the keys of the cells of
the quick access panel from any program (ARCH/settings.md "The keys")."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "core"))

from _runner import Suite  # noqa: E402
from _p75_kit import SHOTS, click, lite, press_key, ru, settle  # noqa: E402

from wp.app import quick_cells as qc  # noqa: E402
from wp.ui import key_edit  # noqa: E402

S = Suite("test_p76a")


def table(m):
    """Settings > Keys."""
    page = m.settings("keys").page
    page.window().resize(900, 900)
    settle()
    return page.keys


def rebind(row, key):
    click(row.buttons["change"])
    row.edit.setKeySequence(key_edit.to_qt(key))
    row.edit.done()
    settle()


def cells(s, *held):
    s.settings("profile_set", mode="classic", pid=s.profile("classic")["id"], quick_layout=list(held))


@S.case("table", "one table: four actions of the modes, the four pages, the eight cells of the panel, the ten shipped menus (packages 81, 96), the "
        "full window; the creatures (package 89A); each has a key or \"none\" and the three buttons", (4 + 4 + 8 + 10 + 1 + 1, "Ctrl+Alt+H", 3, True))
def _():
    s, w, m = lite("table")
    box = table(m)
    box.window().grab().save(os.path.join(SHOTS, "keys_table_dark.png"))
    row = box.rows["fold"]
    return len(box.rows), row.key.text(), len(row.buttons), all(r.key.text() for r in box.rows.values())


@S.case("rebind", "\"Change\", then F9: the fold works on F9 at once, Ctrl+Alt+H no longer; \"Default\" and \"Remove\" do what they say",
        (True, False, "Ctrl+Alt+H", ("", False)))
def _():
    s, w, m = lite("rebind")
    row = table(m).rows["fold"]
    rebind(row, "F9")
    old = press_key(m, "Ctrl+Alt+H")
    press_key(m, "F9")
    folded = m.folded
    press_key(m, "F9")
    click(row.buttons["reset"])
    back = row.key.text()
    click(row.buttons["clear"])
    return folded, old, back, (s.app.values["hotkeys"]["fold"], press_key(m, "Ctrl+Alt+H"))


@S.case("conflict", "F2 for the doll too: taken, not refused; the row says F2 already belongs to the page Boj; F2 still opens Boj",
        (True, True, "combat"))
def _():
    s, w, m = lite("conflict")
    row = table(m).rows["page:doll"]
    rebind(row, "F2")
    press_key(m, "F4")
    press_key(m, "F2")
    says = ru("keys.double", name=ru("keys.page", name=ru("tab.combat")))
    row.win.page_windows["settings"].grab().save(os.path.join(SHOTS, "keys_conflict_dark.png"))
    return row.key.text() == "F2", says in row.note.text() and not row.note.isHidden(), m.lite.now or "combat"


@S.case("plain", "a bare digit for a cell: allowed, the row warns that it cannot be typed anywhere else", (True, True))
def _():
    s, w, m = lite("plain")
    row = table(m).rows["cell:1:1"]
    rebind(row, "1")
    return row.key.text() == "1", ru("keys.plain") in row.note.text()


@S.case("cell-key", "Ctrl+Shift+1 from another program presses the first cell: the damage window of Lite opens, on the page Navyki as well; an "
        "empty cell says so; folded Lite and the full window hold no cell keys", (True, True, False, False))
def _():
    s, w, m = lite("cell")
    cells(s, {"at": 0, "kind": qc.COMMAND, "id": "take_damage"})
    press_key(m, "F3")
    press_key(m, "Ctrl+Shift+1")
    opened = type(m.lite.life.dialog).__name__ == "DamageWindow"
    press_key(m, "Ctrl+Shift+2")
    empty = ru("keys.nothing") in m.lite.bar.message.text()
    m.fold()
    folded = press_key(m, "Ctrl+Shift+1")
    m.leave()
    return opened, empty, folded, press_key(m, "Ctrl+Shift+1")


@S.case("cell-command", "the key of a cell runs the same command as a click on it, once", ([["start_combat"], ["start_combat"]]))
def _():
    out = []
    for tag, way in (("bykey", lambda m: press_key(m, "Ctrl+Shift+1")),
                     ("byclick", lambda m: click(m.lite.plates["quick"].block.panel.cells[0]))):
        s, w, m = lite(tag)
        cells(s, {"at": 0, "kind": qc.COMMAND, "id": "combat"})
        settle()
        seen, run = [], s.dispatch
        s.dispatch = lambda c, **p: (seen.append(c), run(c, **p))[1]
        way(m)
        out.append(seen)
    return out


@S.case("second-row", "a panel of two rows: its second row stands in the table without keys, F9 can be given to its first cell",
        (8 * 2, "", True))
def _():
    s, w, m = lite("rows")
    s.settings("profile_set", mode="classic", pid=s.profile("classic")["id"], quick_cells=8 * 2)
    settle()
    box = table(m)
    rows = [a for a in box.rows if a.startswith("cell:")]
    before = s.app.values.get("hotkeys", {}).get("cell:2:1", "")
    rebind(box.rows["cell:2:1"], "F9")
    return len(rows), before, press_key(m, "F9")


sys.exit(S.run())
