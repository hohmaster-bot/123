"""Package 93 (A0): a Rejndzher of level 6 in Ranniag from nothing with the REAL mouse: creation, levels, a spell of the catalog for a
slot, undo, the long rest, the rule set Godbound and back. Run (nobody touches the mouse): python Wp_claude/tests/live/p93_ranger.py"""
import p92_mouse as live
import p92_five as five
from PySide6.QtCore import QPoint, Qt
from PySide6.QtWidgets import QAbstractButton

from wp.model import derived_view as dv
from wp.model import classes as klass

HERO = dict(name="Ranger93", rules="ranniag", cls="reindzher", family=None, order=None, weapon="longbow")


def state(s):
    return {c: (p.current, p.max) for c, p in dv.slot_pools(s.character).items()}, klass.mana(s.character)


def tab(p, name):
    tabs = p.main.blocks["tabs"]
    tabs.select(name)
    five.settle()
    return tabs.pages[name]


def press(p, page, key):
    b = page.buttons[key]
    if not (b.isVisible() and b.isEnabled()):
        five.FOUND.append(("no button", key))
        return
    live.click(b)
    five.settle()


def row(page, name):
    at = next((i for i, r in enumerate(page.rows) if any(name in str(x) for x in r)), None)
    if at is None:
        five.FOUND.append(("no row", ascii(name), len(page.rows)))
        return False
    page.table.scrollToItem(page.table.item(at, 0))
    five.settle()
    live.click(page.table.viewport(), pos=page.table.visualItemRect(page.table.item(at, 0)).center())
    five.settle()
    return page.selected() is not None


def rules(p, mid):
    from wp.ui.page_window import open_page
    page = open_page(p.main, "catalogs").page
    five.settle()
    page.kind.setCurrentIndex(page.kind.findData("mechanics"))
    five.settle()
    page.select([getattr(r, "id", None) for r in page.rows].index(mid))
    p.main.answer = True
    key = "add" if page.buttons["add"].isVisible() else "buy"
    press(p, page, key)
    for w in list(p.main.page_windows.values()):
        w.close()
    five.settle()


def play(p, h):
    s = p.session
    print("level 1", state(s))
    for level in range(2, 7):
        five.ok(p, h, "experience", s.dispatch("add_experience", amount=20000 if level == 2 else 5000))
        five.level_up(p, h, level)
    print("level", s.character.level, state(s))
    if "reind_spells" not in [f.fid.split("@")[0] for f in s.character.feats]:
        five.FOUND.append(("the ability of the spells did not come by the level", [f.fid for f in s.character.feats]))
    five.ok(p, h, "wisdom", s.dispatch("edit_ability", name="wis", base=14))
    five.ok(p, h, "training", s.dispatch("edit_character", training=5000))
    print("Wis 14", state(s))
    page = tab(p, "spells")
    page.mode.setCurrentIndex(1)
    page.circle.setCurrentIndex(max(0, page.circle.findData("1")))
    five.settle()
    name = str(page.rows[3][1])
    if row(page, name):
        press(p, page, "buy")
        five.accept(page.circle_dialog)
    page.mode.setCurrentIndex(0)
    five.settle()
    print("known", ascii([(x.name, x.circle) for x in s.character.spells]))
    if s.character.spells and row(page, s.character.spells[0].name):
        five.rest(p, h, "long")
        seen = [state(s)]
        press(p, tab(p, "spells"), "cast")
        seen.append(state(s))
        live.key(p.main, Qt.Key_Z, Qt.ControlModifier)
        five.settle()
        seen.append(state(s))
        press(p, tab(p, "spells"), "cast")
        rules(p, "godbound")
        seen.append(state(s))
        rules(p, "ranniag")
        seen.append(state(s))
        five.rest(p, h, "long")
        seen.append(state(s))
        for x in seen:
            print("  ", x)
        want = [({1: (2, 2)}, 0), ({1: (1, 2)}, 0), ({1: (2, 2)}, 0), ({}, 3), ({1: (1, 2)}, 0), ({1: (2, 2)}, 0)]
        if seen != want:
            five.FOUND.append(("slots", seen, want))
    p.main.grab().save(live.os.environ.get("P93_PIC", "")) if live.os.environ.get("P93_PIC") else None


if __name__ == "__main__":
    five.HEROES = (HERO,)
    five.play = play
    live.main([])
