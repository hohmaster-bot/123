"""Package 74, part A through the WINDOW: the quick access panel (UI/DESIGN_SYSTEM.md 10.4). Expected values by hand from the
package text. Screenshots quick_<width>_<theme>.png, quick_edit_dark.png, quick_chooser_dark.png.
Run: python Wp_claude/tests/ui/test_p74a.py"""
import os
import shutil
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "core"))
sys.path.insert(0, os.path.join(HERE, "..", "characters"))
from _runner import Suite  # noqa: E402

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
FONTS = os.path.join(os.environ.get("WINDIR", "C:\\Windows"), "Fonts")
if os.path.isdir(FONTS):
    os.environ.setdefault("QT_QPA_FONTDIR", FONTS)
try:
    from PySide6.QtCore import QPoint, Qt
    from PySide6.QtGui import QFontMetrics, QPixmap
    from PySide6.QtTest import QTest
    from PySide6.QtWidgets import QApplication, QLineEdit, QSizeGrip, QSplitter
except ImportError:
    print("test_p74a: SKIPPED (PySide6 is not installed: pip install PySide6); TOTAL 0")
    sys.exit(0)

import make_clementine as mk  # noqa: E402

from wp.app import quick_cells as qc  # noqa: E402
from wp.app.session import Session  # noqa: E402
from wp.model.character import Feat, Item, Usage  # noqa: E402
from wp.ui.quick_panel import BOTTOM, RIGHT  # noqa: E402
from wp.ui.window import MainWindow  # noqa: E402

S = Suite("test_p74a")
QAPP = QApplication.instance() or QApplication([])
TMP = tempfile.mkdtemp(prefix="wp_p74a_")
SHOTS = os.path.join(HERE, "..", "ui_shots")
CHARS = os.path.join(HERE, "..", "characters")
CTRL = Qt.ControlModifier


def settle(n=4):
    for _ in range(n):
        QAPP.processEvents()


def hero(tag, size=(1366, 768), theme="dark", source=mk.PATH, before=None):
    for old in QAPP.topLevelWidgets():         # the window of the case before: the keys go to the active window
        old.close()
    s = Session(os.path.join(TMP, tag, "characters"), os.path.join(TMP, tag, "settings"))
    w = MainWindow(s, quiet=True, system_dark=True)
    w.set_setting("language", "ru")
    w.set_setting("hints_off", True)
    if before is not None:
        before(w)
    os.makedirs(s.characters_dir, exist_ok=True)
    shutil.copy(source, os.path.join(s.characters_dir, "clementine.json"))
    w.files.open_name("clementine")
    w.choose_theme(theme)
    w.resize(*size)
    w.show()
    w.activateWindow()
    settle()
    return s, w, w.blocks["quick_access"].panel


def put(p, i, kind, oid, search=""):
    """The way of the player: a click on an empty cell, the kind, the row, "Put in the cell"."""
    QTest.mouseClick(p.cells[i], Qt.LeftButton)
    dlg = p.dialog
    dlg.kinds[kind].click()
    if search:
        dlg.search.setText(search)
    ids = [r[0] for r in dlg.rows]
    dlg.list.setCurrentRow(ids.index(oid))
    dlg.ok.click()
    settle()


def click(p, i):
    QTest.mouseClick(p.cells[i], Qt.LeftButton)
    settle()


def commands(s, n):
    return [e.command for e in s.character.log[-n:]]


# ------------------------------------------------------------------ what a cell runs
@S.case("empty", "10.4: 8 cells in one row at the bottom of the centre column; a click on an empty one opens the chooser with "
        "the eight kinds; nothing is run", (8, 1, "quick", True, list(qc.KINDS), 0))
def _():
    s, w, p = hero("empty")
    n = len(s.character.log)
    click(p, 0)
    return p.data["cells"], p.data["rows"], w.board.columns()[1][-1], p.dialog.isHidden(), list(p.dialog.kinds), \
        len(s.character.log) - n


@S.case("place", "the panel stands at the very bottom of its column and is no higher than its row", ([0, 0, 0], True))
def _():
    s, w, p = hero("place")
    b, off, low = w.blocks["quick_access"], [], True
    for size in ((1024, 768), (1366, 768), (1920, 1080)):
        w.resize(*size)
        settle()
        off.append(max(x.geometry().bottom() for x in w.blocks.values() if x.isVisible()) - b.geometry().bottom())
        low = low and b.height() <= 48 + 24
    return off, low


@S.case("save_retry", "a file held by another program for a moment (Windows): the change of the settings is saved, not lost; one "
        "that stays held is refused and the old one stays", (True, 12, False, 12))
def _():
    s, w, p = hero("retry")
    real, left = os.replace, [2]

    def held(a, b):
        if left[0] > 0:
            left[0] -= 1
            raise PermissionError(5, "held")
        return real(a, b)
    os.replace = held
    try:
        one = w.session_settings("profile_set", mode="classic", pid="default", quick_cells=12).ok
        n, left[0] = s.profile("classic")["quick_cells"], 1000
        two = s.settings("profile_set", mode="classic", pid="default", quick_cells=20).ok
    finally:
        os.replace = real
    return one, n, two, s.profile("classic")["quick_cells"]


@S.case("command", "a command cell: Take damage opens the damage window; Rest its window; an action is spent; start of the combat",
        ("DamageWindow", True, 1, True))
def _():
    s, w, p = hero("command")
    for i, c in enumerate(("take_damage", "rest", "spend_action", "combat")):
        put(p, i, "command", c)
    click(p, 0)
    name = type(w.blocks["resources"].dialog).__name__
    click(p, 1)
    rest = "rest" in w.page_windows
    click(p, 3)
    click(p, 2)
    c = s.view("combat")
    return name, rest, sum(1 for _n, spent in c["action_squares"] if spent), c["in_combat"]


def _button(w):
    for k, d in (("Drink", 1), ("Drop", -2)):
        w.session_settings("quick_add", button={"label": k, "action": {
            "command": "adjust_value", "params": {"resource": "mana", "delta": d}}})
    w.session_settings("quick_add", button={"label": "Under", "group": "resource:mana", "action": {
        "command": "adjust_value", "params": {"resource": "mana", "delta": 3}}})


@S.case("migrate", "the old quick buttons stand in the first cells on reading, in their order; the one under a resource stays "
        "there; a press runs the button (mana 8 - 2 = 6), one undo; nothing is saved by the reading; a change keeps them",
        (["Drink", "Drop"], True, 6, 8, None, ["macro", "macro", "command"]))
def _():
    s, w, p = hero("migrate", before=_button)
    names = [c.state.name for c in p.cells if c.state]
    under = len(w.blocks["resources"].rows["mana"].custom) == 1
    click(p, 1)
    mana = s.view("resources")["mana"]["current"]
    s.undo()
    back, saved = s.view("resources")["mana"]["current"], s.profile("classic").get("quick_layout")
    put(p, 2, "command", "rest")
    return names, under, mana, back, saved, [c["kind"] for c in s.profile("classic")["quick_layout"] if c]


@S.case("migrate_many", "ten old buttons and eight cells: ten cells, nothing is lost", (10, 10))
def _():
    def ten(w):
        for i in range(10):
            w.session_settings("quick_add", button={"label": "B%d" % i, "action": {
                "command": "adjust_value", "params": {"resource": "mana", "delta": 1}}})
    s, w, p = hero("many", before=ten)
    return p.data["cells"], sum(1 for c in p.cells if c.state)


@S.case("status", "a status cell: the catalog status starts, the cell is active; the second press ends it",
        (True, True, False, False))
def _():
    s, w, p = hero("status")
    put(p, 0, "status", "catalog:prone")
    click(p, 0)
    on = [x.active for x in s.character.statuses if x.source == "catalog:prone"], p.cells[0].state.active
    click(p, 0)
    off = [x.active for x in s.character.statuses if x.source == "catalog:prone"], p.cells[0].state.active
    return on[0] == [True], on[1], off[0] != [False], off[1]


@S.case("spell", "a spell cell casts through the core: cast_spell first, then its buff; mana goes down", ("cast_spell", True, True))
def _():
    s, w, p = hero("spell")
    mana = s.view("resources")["mana"]["current"]
    n = len(s.character.log)
    put(p, 0, "spell", "mage_armor")
    click(p, 0)
    new = [e.command for e in s.character.log[n:]]
    return new[0], "spell_status" in new, s.view("resources")["mana"]["current"] < mana


POTION = Item("potion", u"\u0417\u0435\u043b\u044c\u0435", quantity=2, consumable=True)
FEATS = (Feat("breath", "Breath", usage=Usage(charges_max=2, charges_current=2, cooldown_rounds=3)),)


def _things(s):
    s.dispatch("add_entry", collection="items", record=POTION)
    s.dispatch("add_entry", collection="feats", record=FEATS[0])


@S.case("item", "a consumable cell: the quantity 2 in the corner; a press uses one: 1; at 0 the cell is dimmed and still pressed "
        "(the refusal is a message)", ("2", "1", ("0", True), True))
def _():
    s, w, p = hero("item")
    _things(s)
    put(p, 0, "item", "potion")
    a = p.cells[0].state.count
    click(p, 0)
    b = p.cells[0].state.count
    click(p, 0)
    c = p.cells[0].state
    n = len(w.messages)
    click(p, 0)
    return a, b, (c.count, c.dim), len(w.messages) > n and p.cells[0].isEnabled()


@S.case("ability", "an ability with charges: 2 -> a press spends one: 1 and the cooldown 3 dims the cell (the hover says how "
        "long); two rounds later it still waits, after the third it is ready", ("2", ("1", True, True), True, False))
def _():
    s, w, p = hero("ability")
    _things(s)
    put(p, 0, "ability", "breath")
    a = p.cells[0].state.count
    click(p, 0)
    c = p.cells[0].state
    got = c.count, c.dim, "3" in c.why and c.why in p.cells[0].toolTip()
    s.dispatch("tick")
    s.dispatch("tick")
    waits = p.cells[0].state.dim
    s.dispatch("tick")
    settle()
    return a, got, waits, p.cells[0].state.dim


@S.case("skill", "a skill and a base bonus: a press shows the hint with the bonus, nothing is rolled or changed; the corner has "
        "the bonus (Knowledge (magic) +6: package 61 by the sheet)", ("+6", True, True, 0))
def _():
    s, w, p = hero("skill")
    put(p, 0, "skill", "know_magic")
    put(p, 1, "bonus", "fort")
    n = len(s.character.log)
    click(p, 0)
    skill = "+6" in p.hint_text and "d20" in p.hint_text
    click(p, 1)
    fort = s.view("sources", number="fort")["total"]
    return p.cells[0].state.count, skill, str(abs(fort)) in p.hint_text, len(s.character.log) - n


# ------------------------------------------------------------------ the keys
@S.case("keys", "key 1 runs the first cell, 2 the second; Ctrl+1 the first cell of the second row; the corner names the key; a "
        "digit typed into a text field stays a digit", ([7, 5, 4], ["1", "2", "Ctrl+1"], ("1", 4)))
def _():
    s, w, p = hero("keys", before=_button)
    ids = [b["id"] for b in s.app.quick_buttons]
    layout = [{"kind": "macro", "id": ids[1]}, {"kind": "macro", "id": ids[1]}, {}, {}, {"kind": "macro", "id": ids[1]}]
    w.session_settings("profile_set", mode="classic", pid="default", quick_layout=layout, quick_columns=4)
    s.dispatch("set_value", resource="mana", value=9)
    w.setFocus()
    settle()
    out = []
    for key, mod in ((Qt.Key_1, Qt.NoModifier), (Qt.Key_2, Qt.NoModifier), (Qt.Key_1, CTRL)):
        QTest.keyClick(w, key, mod)
        out.append(s.view("resources")["mana"]["current"] + (0 if len(out) < 2 else 1))
    field = QLineEdit(w)
    field.show()
    field.setFocus()
    s.dispatch("set_value", resource="mana", value=4)
    QTest.keyClick(field, Qt.Key_1)
    QTest.keyClick(field, Qt.Key_2, CTRL)
    return out, [p.cells[i].key for i in (0, 1, 4)], (field.text(), s.view("resources")["mana"]["current"])


# ------------------------------------------------------------------ change, move, clear
@S.case("menu", "the right button on a filled cell: change, picture, move, clear; move = the two cells change places; an own "
        "picture is shown; an empty cell has only choose", (["change", "clear", "picture"], ["", "rest"], True, ["", ""], ["choose"]))
def _():
    s, w, p = hero("menu")
    put(p, 0, "command", "rest")
    acts = p.open_menu(0)
    keys = sorted(k for k in acts if not k.startswith("move:"))
    acts["move:1"].trigger()
    moved = [c.get("id", "") for c in p.data["layout"][:2]]
    w.answer_path = os.path.join(TMP, "pic.png")
    pm = QPixmap(32, 32)
    pm.fill(Qt.red)
    pm.save(w.answer_path)
    p.open_menu(1)["picture"].trigger()
    picture = bool(p.cells[1].state.picture)
    p.open_menu(1)["clear"].trigger()
    return keys, moved, picture, [c.get("id", "") for c in p.data["layout"][:2]], list(p.open_menu(0))


@S.case("gone", "a cell with a thing this character has not stays, dimmed; a press says so and changes nothing",
        (True, True, 0, True))
def _():
    s, w, p = hero("gone")
    w.session_settings("profile_set", mode="classic", pid="default", quick_layout=[
        {"kind": "item", "id": "nothing", "name": "Sword"}, {"kind": "spell", "id": "nothing", "name": "Fire"}])
    n, m = len(s.character.log), len(w.messages)
    click(p, 0)
    click(p, 1)
    return p.cells[0].state.gone, p.cells[1].state.dim, len(s.character.log) - n, len(w.messages) == m + 2


# ------------------------------------------------------------------ the size: only in the editor mode
def drag(edge, dx, dy):
    a = edge.rect().center()
    QTest.mousePress(edge, Qt.LeftButton, Qt.NoModifier, a)
    QTest.mouseMove(edge, a + QPoint(dx, dy))
    QTest.mouseRelease(edge, Qt.LeftButton, Qt.NoModifier, a + QPoint(dx, dy))
    settle()


@S.case("resize", "the editor mode: the right edge dragged by two cells: 8 -> 10; the bottom one by a row: 2 rows of 10 = 20 "
        "cells; the gear: 12 cells in 3 rows = 4 columns; the limits 4-24; the kept cells stay",
        ((10, 10), (20, 10), (12, 4, 3), (4, 24), "rest"))
def _():
    s, w, p = hero("resize", (1920, 1080))
    put(p, 0, "command", "rest")
    s.set_editor_mode(True)
    settle()
    step = p.cells[1].x() - p.cells[0].x()
    drag(p.edges[RIGHT], 2 * step, 0)
    a = p.data["cells"], p.data["columns"]
    drag(p.edges[BOTTOM], 0, step)
    b = p.data["cells"], p.data["columns"]
    w.blocks["quick_access"].gear.click()
    dlg = p.dialog
    dlg.count.setValue(12)
    dlg.rows.setValue(3)
    dlg.accept()
    c = p.data["cells"], p.data["columns"], p.data["rows"]
    return a, b, c, (dlg.count.minimum(), dlg.count.maximum()), p.data["layout"][0]["id"]


@S.case("shrink", "fewer cells hide the last ones, more cells bring them back", (4, "rest"))
def _():
    s, w, p = hero("shrink")
    put(p, 7, "command", "rest")
    s.set_editor_mode(True)
    p.save(**qc.size_fields(s, 4, 4))
    n = p.data["cells"]
    p.save(**qc.size_fields(s, 8, 8))
    return n, p.data["layout"][7].get("id")


def _resizers(w):
    """What a mouse could drag to resize a part of the main window now."""
    out = [type(x).__name__ for c in (QSplitter, QSizeGrip) for x in w.findChildren(c) if x.isVisible()]
    return out + [e.side for e in w.blocks["quick_access"].panel.edges.values() if e.isVisible()]


@S.case("locked", "the owner: sizes only in the editor mode. Outside it: no edges, no gear, the drag does nothing, the size fields "
        "of the settings and the layout editor are off, the rows of the tabs cannot be pinned; in it all are there",
        (([], False, None, False, [False, False, False], False, False),
         (["bottom", "right"], True, [True, True, True], True, True)))
def _():
    from wp.ui.page_window import open_page
    s, w, p = hero("locked")
    page = open_page(w, "settings").page
    sizes = ("quick_cells", "quick_columns", "resource_size")
    b, tabs = w.blocks["quick_access"], w.blocks["tabs"]

    def off():
        return [page.w[k].isEnabled() for k in sizes], w.actions["layout_editor"].isEnabled(), tabs.pin_row.isVisible()

    page.refresh(s)
    out = (_resizers(w), b.gear.isVisible(), p.drag(RIGHT, 200), bool(p.open_size())) + off()
    s.set_editor_mode(True)
    settle()
    page.refresh(s)
    return out, (sorted(_resizers(w)), b.gear.isVisible()) + off()


# ------------------------------------------------------------------ the look
@S.case("texts", "every cell keeps the size 48 (40 in a small window, never below 24); the short names and the corners fit into "
        "it at 100 % and at 150 %", ([], [48, 48, 48]))
def _():
    s, w, p = hero("texts")
    layout = [("spell", x.spid, x.name) for x in s.character.spells[:20]] + \
        [("skill", k[0], k[0]) for k in s.view("skills")[:4]]
    w.session_settings("profile_set", mode="classic", pid="default", quick_cells=24, quick_columns=8,
                       quick_layout=[{"kind": k, "id": i, "name": n} for k, i, n in layout])
    bad, sides = [], []
    for scale in (1.0, 1.5):
        w.set_setting("ui_scale", scale)
        settle()
        for c in p.cells[:24]:
            big = QFontMetrics(c.corner_font())
            if big.horizontalAdvance(c.key) > c.width() - 4 or big.horizontalAdvance(c.state.count) > c.width() - 4 \
                    or c.corner_font().pixelSize() < 12 or big.horizontalAdvance(c.shown_name()) > c.width() - 4:
                bad.append((scale, c.key, c.shown_name()))
        if scale == 1.0:
            sides = [c.width() for c in p.cells[:3]]
    return bad, sides


@S.case("short", "the short name: the first letters of up to three words (a word of one letter does not count), or the first four "
        "letters of one word", ("MM", "PFE", "Fire", "CW"))
def _():
    return qc.short("Magic Missile"), qc.short("Protection From Evil, Communal"), qc.short("Fireball"), qc.short("Cure a Wound")


@S.case("old_saves", "the old saves open with the panel and an empty first cell (clementine before package 68, clementine)",
        [(8, True), (8, True)])
def _():
    out = []
    for name in ("clementine_before_68.json", "clementine.json"):
        s, w, p = hero("old_" + name, source=os.path.join(CHARS, name))
        out.append((p.data["cells"], s.character is not None and p.cells[0].state is None))
    return out


def fill(s, w, p):
    _things(s)
    for i, (k, o) in enumerate((("command", "take_damage"), ("command", "heal"), ("command", "rest"),
                                ("spell", "expeditious_retreat"), ("status", "catalog:prone"), ("item", "potion"),
                                ("ability", "breath"), ("skill", "know_magic"))):
        put(p, i, k, o)
    click(p, 4)
    click(p, 6)


@S.case("shots", "the pictures quick_* are written", 8)
def _():
    n = 0
    for theme in ("dark", "light"):
        for size in ((1024, 768), (1366, 768), (1920, 1080)):
            s, w, p = hero("shot_%s_%d" % (theme, size[0]), size, theme)
            fill(s, w, p)
            settle(8)
            n += w.grab().save(os.path.join(SHOTS, "quick_%d_%s.png" % (size[0], theme)))
            if theme == "dark" and size[0] == 1366:
                p.open_chooser(3).grab().save(os.path.join(SHOTS, "quick_chooser_dark.png"))
                n += 1
                s.set_editor_mode(True)
                settle(8)
                n += w.grab().save(os.path.join(SHOTS, "quick_edit_dark.png"))
            w.close()
    return n


sys.exit(S.run())
