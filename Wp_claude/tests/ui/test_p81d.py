"""Package 81 D (owner 2026-12-23, ARCH/settings.md "Radial menus"): the shipped wheels, through the window.
Six wheels on F1-F6 (pages, attacks, actions, maneuvers, spells, stances); spells and stances are new sources; a wheel
with nothing for the character takes no key; "Add the standard wheels"; a key already used is not taken away.
Run: python Wp_claude/tests/ui/test_p81d.py"""
import os
import sys
import tempfile
from dataclasses import replace

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "core"))
from _runner import Suite  # noqa: E402

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
FONTS = os.path.join(os.environ.get("WINDIR", "C:\\Windows"), "Fonts")
if os.path.isdir(FONTS):
    os.environ.setdefault("QT_QPA_FONTDIR", FONTS)
try:
    from PySide6.QtWidgets import QApplication
except ImportError:
    print("test_p81d: SKIPPED (PySide6 is not installed: pip install PySide6); TOTAL 0")
    sys.exit(0)

from wp.app import key_table as kt  # noqa: E402
from wp.app import radial_data as rm  # noqa: E402
from wp.app.session import Session  # noqa: E402
from wp.core.damage import Pool  # noqa: E402
from wp.model.character import Character, Feat, Spell  # noqa: E402
from wp.ui import lite_mode  # noqa: E402
from wp.ui import radial_window  # noqa: E402
from wp.ui.page_window import open_page  # noqa: E402
from wp.ui.radial_box import RadialBox  # noqa: E402
from wp.ui.window import MainWindow  # noqa: E402

S = Suite("test_p81d")
QAPP = QApplication.instance() or QApplication([])
TMP = tempfile.mkdtemp(prefix="wp_p81d_")
SIX = ("pages", "attacks", "actions", "maneuvers", "spells", "stances")
CRANE = Feat(fid="crane", title="Crane", is_stance=True)
TIGER = Feat(fid="tiger", title="Tiger", is_stance=True)


def settle(n=4):
    for _ in range(n):
        QAPP.processEvents()


def window(tag, **kw):
    for old in QAPP.topLevelWidgets():
        old.close()
    s = Session(os.path.join(TMP, tag, "characters"), os.path.join(TMP, tag, "settings"))
    w = MainWindow(s, quiet=True, system_dark=True)
    w.set_setting("language", "ru")
    w.set_setting("hints_off", True)
    s.new("Hero", Character(**kw))
    s.save()
    w.files.open_name("Hero")
    w.resize(1440, 900)
    w.show()
    settle()
    return s, w


def lite(w):
    m = lite_mode.of(w)
    m.start()                              # as the program does: the keys follow every change
    m.enter()
    settle()
    return m


def menu_keys(m):
    return {a[len(kt.MENU):]: k for a, k in m.hotkeys.keys.items() if kt.is_menu(a)}


def spell(spid, circle):
    return Spell(spid=spid, name=spid.upper(), circle=circle)


@S.case("six", "the shipped wheels and their keys F1 ... F6; package 96: the skills and three creatures",
        (SIX + ("skills", "creature_1", "creature_2", "creature_3"), ("F1", "F2", "F3", "F4", "F5", "F6", "F8", "F9", "F10", "Shift+F9")))
def _():
    s, w = window("six")
    ids = tuple(m["id"] for m in rm.menus(s))
    return ids, tuple(kt.key_of(s, kt.MENU + i) for i in ids)


@S.case("empty", "nothing for the character: no key (F6 goes to other programs); the first stance: the key is taken",
        ((False, False, True), (True, "F6")))
def _():
    s, w = window("empty")
    m = lite(w)
    keys = menu_keys(m)
    before = ("stances" in keys, "spells" in keys, "actions" in keys)
    s.character = replace(s.character, feats=(CRANE,))
    assert s.dispatch("set_active_stance", fid="crane").ok
    settle()
    keys = menu_keys(m)
    m.leave()
    return before, ("stances" in keys, keys.get("stances"))


@S.case("short-pair", "F5 stays taken for the spells page although the spells wheel is empty only when the page exists",
        (False, "F2"))
def _():
    s, w = window("pair")
    m = lite(w)
    got = ("menu:spells" in m.hotkeys.keys, m.hotkeys.keys.get("page:combat"))
    m.leave()
    return got


@S.case("full-window", "the full window: the key of an empty wheel is left to the window", (None, "stances"))
def _():
    from PySide6.QtCore import QEvent, Qt
    from PySide6.QtGui import QKeyEvent
    s, w = window("full")
    event = QKeyEvent(QEvent.KeyPress, Qt.Key_F6, Qt.NoModifier)
    before = w.full_keys.found(event)
    s.character = replace(s.character, feats=(CRANE,))
    got = w.full_keys.found(event)
    return before, got and got[1]


@S.case("empty-note", "Settings: an empty wheel says so; one with items does not", (True, False))
def _():
    s, w = window("note")
    page = open_page(w, "settings").page
    settle()
    box = page.findChild(RadialBox)
    lines = {m["id"]: box.menus.item(i).text() for i, m in enumerate(box.rows)}
    word = "(%s)" % w.tr("menus.empty")
    return word in lines["stances"], word in lines["actions"]


@S.case("spells-order", "the spells: the favourite first, then the last cast, then by circle",
        ["c3", "b2", "a0", "d5"])
def _():
    s, w = window("order", level=9, caster="slots", slots={2: Pool(1, 1)}, spells=(spell("a0", 0), spell("b2", 2), spell("c3", 3), spell("d5", 5)))
    assert s.dispatch("set_favorite", kind="spell", oid="c3", on=True).ok
    assert s.dispatch("cast_spell", circle=2, spid="b2").ok
    menu = radial_window.open_menu(w, "spells")
    got = [c["id"] for c in menu.circles[0]]
    menu.cancel()
    return got


@S.case("stances-press", "a press switches a stance on; another one takes its place; the active one is lit",
        ("crane", True, "tiger", False))
def _():
    s, w = window("stances", feats=(CRANE, TIGER))

    def press(fid):
        menu = radial_window.open_menu(w, "stances")
        menu.choose([c["id"] for c in menu.circles[0]].index(fid))
        settle()

    def lit(fid):
        menu = radial_window.open_menu(w, "stances")
        on = menu.states[[c["id"] for c in menu.circles[0]].index(fid)].active
        menu.cancel()
        return on

    press("crane")
    one = s.character.active_stance, lit("crane")
    press("tiger")
    return one + (s.character.active_stance, lit("crane"))


THREE = [{"id": "pages", "name": "", "source": "pages", "items": []},
         {"id": "attacks", "name": "", "source": "attacks", "items": []},
         {"id": "menu_1", "name": "Mine", "source": "list", "items": [{"kind": "command", "id": "heal", "name": ""}]}]


def with_own(tag):
    """A character with wheels of its own: two standard ones and one the player made, on F4."""
    s, w = window(tag)
    w.session_settings("menu_delete", mid="actions")
    for mid in ("maneuvers", "spells", "stances"):
        w.session_settings("menu_delete", mid=mid)
    r = w.session_settings("menu_add", name="Mine")
    mid = r.info["id"]
    w.session_settings("key_set", action=kt.MENU + mid, key="F4")
    return s, w, mid


@S.case("add-standard", "'Add the standard wheels' adds the missing ones after the own, the others stay; twice: refused",
        (["pages", "attacks", True], ["actions", "maneuvers", "spells", "stances"], "menus_all_there"))
def _():
    s, w, mid = with_own("add")
    before = [m["id"] for m in rm.menus(s)]
    assert w.session_settings("menus_add_shipped").ok
    after = [m["id"] for m in rm.menus(s)]
    again = s.settings("menus_add_shipped")
    return [before[0], before[1], mid in before], after[len(before):], again.reason      # those of package 96 come by themselves


@S.case("key-taken", "the key the own wheel has is not taken away: the standard one stands without a key, with a note",
        ("", "F4", "F3", True))
def _():
    s, w, mid = with_own("taken")
    w.session_settings("menus_add_shipped")
    page = open_page(w, "settings").page
    settle()
    box = page.findChild(RadialBox)
    box.add_shipped  # noqa: B018 (the button's own method)
    line = next(box.menus.item(i).text() for i, m in enumerate(box.rows) if m["id"] == "maneuvers")
    note = w.tr("menus.key_taken", taken="F4", name=kt.name(s, w.tr, kt.MENU + mid))
    return (kt.key_of(s, "menu:maneuvers"), kt.key_of(s, kt.MENU + mid), kt.key_of(s, "menu:actions"), note in line)


@S.case("button", "the button stands in the settings: off with all six there, on when one is gone", (False, True, 10))
def _():
    s, w = window("button")
    page = open_page(w, "settings").page
    settle()
    box = page.findChild(RadialBox)
    all_there = box.buttons["add_shipped"].isEnabled()
    w.session_settings("menu_delete", mid="stances")
    settle()
    box.refresh(s)
    one_gone = box.buttons["add_shipped"].isEnabled()
    box.buttons["add_shipped"].click()
    settle()
    return all_there, one_gone, len(rm.menus(s))


if __name__ == "__main__":
    sys.exit(S.run())
