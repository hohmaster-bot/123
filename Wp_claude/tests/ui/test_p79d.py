"""Package 79 B and C: a key held or pressed (a fake GetAsyncKeyState and a fake clock), the menu on the screen: the choice by
direction and by a click, cancel, Esc, nothing spent. Run: python Wp_claude/tests/ui/test_p79d.py"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "core"))
from _runner import Suite  # noqa: E402

from _p75_kit import Keys, lite, settle  # noqa: E402

from PySide6.QtCore import QPoint, QPointF, Qt  # noqa: E402
from PySide6.QtTest import QTest  # noqa: E402
from PySide6.QtWidgets import QDialog, QLineEdit  # noqa: E402

from wp.app import radial_data as rm  # noqa: E402
from wp.app import strike_wheel as sw  # noqa: E402
from wp.ui import hold_keys, radial_window  # noqa: E402
from wp.ui import overlay_win as ow  # noqa: E402

S = Suite("test_p79d")
F1, F2 = ow.parse("F1")[1], ow.parse("F2")[1]


class Held(Keys):
    """The keys of the computer with the state of the keys."""

    def __init__(self):
        super().__init__()
        self.down = set()

    def GetAsyncKeyState(self, vk):
        return -32768 if vk in self.down else 0


class Clock:
    def __init__(self):
        self.ms = 0.0

    def __call__(self):
        return self.ms / 1000.0


def rig(tag, enter=True, **kw):
    """Lite (or the full window) with fake keys and a fake clock: (s, w, m, keys, clock)."""
    s, w, m = lite(tag, enter=False, **kw)
    keys, clock = Held(), Clock()
    m.hotkeys = ow.Hotkeys(keys)
    m.hotkeys.pressed.connect(m.hotkey)
    m.holder = hold_keys.Holder(lambda: m.hotkeys.api, clock=clock)
    if enter:
        w.actions["lite"].trigger()
        settle()
    else:
        m.sync()
    return s, w, m, keys, clock


def down(m, keys, text):
    """The key goes down and Windows says so (WM_HOTKEY)."""
    keys.down.add(ow.parse(text)[1])
    hid = next(i for i, got in keys.now.items() if got == ow.parse(text))
    m.hotkeys.fire(hid)
    settle()


def wait(m, clock, ms):
    clock.ms += ms
    m.holder.tick()
    settle()


def up(m, keys, clock, text, ms=0):
    clock.ms += ms
    keys.down.discard(ow.parse(text)[1])
    m.holder.tick()
    settle()


def page(m):
    return m.lite.page()["id"]


def aim(menu, i):
    """The mouse goes towards the item i (not as far as it)."""
    x, y = menu.ring.centres[i]
    part = (menu.ring.inner + 4) / math.hypot(x, y)          # just out of the grey middle
    menu.point(QPointF(menu.centre.x() + x * part, menu.centre.y() + y * part))


def index(menu, kind, oid):
    return next(i for i, c in enumerate(menu.circles[menu.page]) if (c["kind"], c["id"]) == (kind, oid))


@S.case("short-with-page", "F3 = a page only: at once; F2 = page and attacks menu: up in 100 ms = the combat page, no menu",
        ("skills", "combat", None, False))
def _():
    s, w, m, keys, clock = rig("short")
    w.session_settings("key_set", action="menu:actions", key="")     # package 81: F3 has the Actions menu as shipped
    settle()
    down(m, keys, "F3")
    at_once = page(m)
    up(m, keys, clock, "F3")
    down(m, keys, "F2")
    held = w.radial
    up(m, keys, clock, "F2", 100)
    return at_once, page(m), held, m.holder.timer.isActive()


@S.case("hold", "F2 held: no menu at 150 ms, the attacks menu at 200; up in the middle = nothing happens",
        (None, "attacks", None, "skills", True))
def _():
    s, w, m, keys, clock = rig("hold")
    m.page("skills")
    before = s.character
    down(m, keys, "F2")
    wait(m, clock, 150)
    early = w.radial
    wait(m, clock, 50)
    mid = w.radial.menu_record["id"]
    up(m, keys, clock, "F2", 500)
    return early, mid, w.radial, page(m), s.character is before


@S.case("hold-choose", "F1 (only a menu): open at once; the mouse towards a page and the key up = that page, the old one goes",
        (True, "doll", None))
def _():
    s, w, m, keys, clock = rig("choose")
    down(m, keys, "F1")
    menu = w.radial
    opened = menu is not None and menu.menu_record["id"] == "pages"
    aim(menu, index(menu, "page", "doll"))
    up(m, keys, clock, "F1", 600)
    return opened, page(m), w.radial


@S.case("only-menu-tap", "a key with only a menu up within 250 ms without a choice: the menu stays, a click chooses",
        (True, False, "skills", None))
def _():
    s, w, m, keys, clock = rig("tap")
    down(m, keys, "F1")
    up(m, keys, clock, "F1", 120)
    menu = w.radial
    stays = menu is not None and menu.staying
    polled = m.holder.timer.isActive()
    QTest.mouseClick(menu, Qt.LeftButton, Qt.NoModifier, menu.plate(index(menu, "page", "skills")).center().toPoint())
    settle()
    return stays, polled, page(m), w.radial


@S.case("cancel", "the right button, a click beyond the menu, a click in the middle and Esc: the menu goes, the page stays",
        ([None] * 4, "combat"))
def _():
    s, w, m, keys, clock = rig("cancel")
    out = []
    for how in ("right", "beyond", "middle", "esc"):
        down(m, keys, "F1")
        up(m, keys, clock, "F1", 50)
        menu = w.radial
        if how == "right":
            QTest.mouseClick(menu, Qt.RightButton, Qt.NoModifier, menu.plate(1).center().toPoint())
        elif how == "beyond":
            QTest.mouseClick(menu, Qt.LeftButton, Qt.NoModifier, QPoint(menu.width() - 3, menu.height() - 3))
        elif how == "middle":
            QTest.mouseClick(menu, Qt.LeftButton, Qt.NoModifier, menu.centre.toPoint())
        else:
            assert ow.ESC_ID in keys.now, "Esc is asked of Windows while the menu is open"
            m.hotkeys.fire(ow.ESC_ID)
        settle()
        out.append(w.radial)
        assert ow.ESC_ID not in keys.now, "Esc is given back"
    return out, page(m)


@S.case("esc-while-held", "Esc while the key is still down: the menu goes; the key up afterwards does nothing",
        (None, "combat"))
def _():
    s, w, m, keys, clock = rig("esc")
    down(m, keys, "F1")
    aim(w.radial, 1)
    m.hotkeys.fire(ow.ESC_ID)
    up(m, keys, clock, "F1", 500)
    return w.radial, page(m)


@S.case("two-presses", "two fast presses of F2 = the page twice, no menu; a press while the first is not seen up yet counts it",
        ("combat", None, "combat", False))
def _():
    s, w, m, keys, clock = rig("two")
    m.page("skills")
    down(m, keys, "F2")
    up(m, keys, clock, "F2", 60)
    first = page(m)
    m.page("skills")
    down(m, keys, "F2")
    keys.down.discard(F2)          # up, the timer has not looked yet
    clock.ms += 5
    m.page("doll")
    down(m, keys, "F2")            # the second press ends the first one
    second_menu = w.radial
    mid_page = page(m)
    up(m, keys, clock, "F2", 30)
    return first, second_menu, mid_page, m.holder.busy


@S.case("folded", "Lite folded while the key is held: the menu goes, nothing happens; folded Lite gives the key back",
        (None, False, False))
def _():
    s, w, m, keys, clock = rig("foldheld")
    down(m, keys, "F1")
    aim(w.radial, 1)
    m.fold()
    settle()
    gone = w.radial
    up(m, keys, clock, "F1", 500)
    return gone, m.holder.busy, ow.parse("F1") in keys.now.values()


@S.case("dialog", "a question of the program appears while the key is held: the release does nothing", (None, "combat"))
def _():
    s, w, m, keys, clock = rig("dialog")
    down(m, keys, "F1")
    aim(w.radial, 1)
    box = QDialog(w)
    box.setModal(True)
    box.show()
    settle()
    up(m, keys, clock, "F1", 500)
    box.close()
    return w.radial, page(m)


@S.case("nothing-spent", "opening, pointing at every item and cancelling change nothing on the character", True)
def _():
    s, w, m, keys, clock = rig("spent")
    before = s.character
    for mid in ("pages", "attacks", "actions"):
        menu = radial_window.open_menu(w, mid)
        for i in range(len(menu.kinds) if mid == "attacks" else len(menu.circles[0])):
            if mid == "attacks":           # package 87A: its own circles
                menu.moved = True
                menu.point(menu.centre + QPointF(*sw.polar(menu.disc.kinds - 2, i * menu.disc.step)))
            else:
                aim(menu, i)
            menu.detail()
        menu.cancel()
        settle()
    return s.character is before


@S.case("side-attack", "the plate beside the wheel of a lit attack names every bonus of to hit and damage, as the hover of the row does",
        True)
def _():
    s, w, m, keys, clock = rig("centre")
    menu = radial_window.open_menu(w, "attacks")
    menu.moved = True
    span = sw.row(menu.disc, 0, len(menu.kinds[0].weapons))[0]                 # package 87A: the wheel of the attacks
    x, y, wide, _high = sw.box(menu.disc, span)
    menu.point(menu.centre + QPointF(x + wide / 2, y + 2))
    title, text = menu.detail()
    beside = menu.side()
    w.blocks["combat"].refresh(s)
    row = next(r for r in w.blocks["combat"].attack_list.rows if r["id"] == menu.kinds[0].weapons[0].rid)
    widgets = w.blocks["combat"].attack_list.widgets[("attack", row["id"])]
    menu.cancel()
    wheel = menu._circle(menu.far())
    damage = widgets["damage"].toolTip().split("\n", 1)[1]              # its first line says what a press does
    return widgets["button"].toolTip() in text and damage in text and not beside.intersects(wheel)


@S.case("wheel", "13 items = two circles; the wheel turns them", (2, 12, 1, 0))
def _():
    s, w, m, keys, clock = rig("wheel")
    items = [{"kind": "command", "id": "heal", "name": "h"}] * 13
    w.session_settings("menu_items", mid="actions", items=items)
    menu = radial_window.open_menu(w, "actions")
    sizes = (len(menu.circles), len(menu.states))
    menu._turn(1)
    second = len(menu.states)
    menu._turn(2)
    third = menu.page
    menu.cancel()
    return sizes + (second, third)


@S.case("edge-open", "opened in a corner of the screen: the menu stays inside and nothing is lit until the mouse moves",
        (True, None))
def _():
    s, w, m, keys, clock = rig("edge")
    menu = radial_window.open_menu(w, "pages", at=QPoint(1, 1))
    hw, hh = menu.ring.half
    inside = menu.centre.x() >= hw - 0.5 and menu.centre.y() >= hh - 0.5
    lit = menu.point(menu.start)
    menu.cancel()
    return inside, lit


@S.case("action-same-journal", "Actions: start of the combat from the menu writes the same journal line as the cell of the panel",
        True)
def _():
    s, w, m, keys, clock = rig("zero", enter=False)

    def last():
        e = s.view("log")[-1]
        return e.command, dict(e.params)

    w.blocks["quick_access"].panel.put(0, {"kind": "command", "id": "combat", "name": "c"})
    settle()
    w.blocks["quick_access"].panel.press(0)
    by_cell = last()
    assert s.undo().ok
    menu = radial_window.open_menu(w, "actions")
    menu.choose(index(menu, "command", "combat"))
    return by_cell == last() and by_cell[0] == "start_combat"


def key_in_full(w, key, how):
    getattr(QTest, how)(w, key)
    settle()


@S.case("full-window", "the full window: F2 short = the character sheet; held = the attacks menu; a text field keeps its keys",
        (1, "attacks", None, None))
def _():
    s, w, m, keys, clock = rig("full", enter=False)
    opened = []
    w.actions["character_sheet"].triggered.connect(lambda *_: opened.append(1))
    w.activateWindow()
    key_in_full(w, Qt.Key_F2, "keyPress")
    clock.ms += 50
    key_in_full(w, Qt.Key_F2, "keyRelease")
    short = len(opened)
    for dlg in [x for x in w.findChildren(QDialog) if x.isVisible()]:
        dlg.close()
    w.activateWindow()
    key_in_full(w, Qt.Key_F2, "keyPress")
    wait(m, clock, 220)
    held = w.radial.menu_record["id"] if w.radial is not None else None
    key_in_full(w, Qt.Key_F2, "keyRelease")
    after = w.radial
    field = QLineEdit(w)
    field.show()
    field.setFocus()
    settle()
    key_in_full(field, Qt.Key_F1, "keyPress")
    typed = w.radial
    key_in_full(field, Qt.Key_F1, "keyRelease")
    return short, held, after, typed


if __name__ == "__main__":
    sys.exit(S.run())
