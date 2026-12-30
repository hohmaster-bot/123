"""Package 87B B-1.14 through the window: the button with the gift beside every price of the creation, the mark, the list
"Gifts", training and money, the words before "Create" and the note; no gift anywhere at a ready character. The sheet
editor and the row of a group in the editor mode.
Run: python Wp_claude/tests/ui/test_p87b_ui.py"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "core"))
from _runner import Suite  # noqa: E402

import _p74_kit as kit  # noqa: E402

from PySide6.QtWidgets import QComboBox, QLabel, QPushButton  # noqa: E402

from wp.app import creation_gifts as gifts  # noqa: E402
from wp.app import creation_rows  # noqa: E402
from wp.app import creation_view as cv  # noqa: E402
from wp.model import mastery as mst  # noqa: E402
from wp.ui import creation_gift as gb  # noqa: E402
from wp.ui import creation_widgets as cw  # noqa: E402
from wp.ui.creation_window import open_creation  # noqa: E402
from wp.ui.form_dialog import open_form  # noqa: E402
from test_p78b import training  # noqa: E402
from test_p79be import strong  # noqa: E402

S = Suite("test_p87b_ui")
FIST = "unarmed_combat"
STORY = "stories"


def window(tag):
    _s, w = strong(tag)
    c = open_creation(w)
    c.show()
    kit.settle()
    return w, c


def by(c, focus, kind=object):
    found = [x for x in c.pages[c.step].findChildren(kind if kind is not object else cw.QWidget)
             if x.property(cw.FOCUS) == focus and x.isVisibleTo(c)]
    return found[0] if found else None


def click(c, focus):
    b = by(c, focus, QPushButton)
    assert b is not None and b.isEnabled(), focus
    b.click()
    kit.settle()


def words(c):
    return [x.text() for x in c.pages[c.step].findChildren(QLabel) if x.isVisibleTo(c)]


def step(c, sid):
    c.go(cv.STEPS.index(sid))
    kit.settle()


def gift_buttons(widget):
    return [b for b in widget.findChildren(QPushButton) if b.property("gift")]


def points(c, what, n, note=""):
    """The small window of training / money: the number, the words, OK."""
    c.quiet = True
    click(c, "gift_" + what)
    dlg = c.gift_dialog
    dlg.number.setValue(n)
    dlg.note.setText(note)
    dlg.accept()
    kit.settle()


@S.case("where", "the steps with prices have the button with the gift, the others none; a free choice of the class has none (package 102, A5)",
        (["race", "training", "things"], True))
def _():
    _w, c = window("where")
    c.session.set_race("mordon")
    c.session.set_class("otstupnik")
    have, small = [], []
    for sid in cv.STEPS:
        step(c, sid)
        found = gift_buttons(c.pages[c.step])
        if found:
            have.append(sid)
        small += [b for b in found if b.minimumWidth() < 24 or b.minimumHeight() < 24 or not b.toolTip()]
    return have, not small


@S.case("beside", "every button with a price has a gift in the same line; in the training it stands in the card of the row (package 102, A8)", [])
def _():
    _w, c = window("beside")
    bad = []
    for sid in ("things",):
        step(c, sid)
        for b in c.pages[c.step].findChildren(QPushButton):
            focus = str(b.property(cw.FOCUS) or "")
            priced = b.isVisibleTo(c) and not b.property("gift") and any(ch.isdigit() for ch in b.text())
            if priced and (focus.endswith("+") or focus.startswith(("offer", "buy"))) and not gift_buttons(b.parentWidget()):
                bad.append((sid, focus, b.text()))
    return bad


@S.case("press", "one press = given: nothing is paid, the mark, the list; \"Remove\" takes it back",
        ((11, 1000, True, 1), (10, 1000, False, 0)))
def _():
    _w, c = window("press")
    step(c, "training")

    def seen():
        page, ch = c.pages[c.step], c.session.character
        return (ch.ability("str").base, ch.training, any(x.shown and x.head is not None for x in page.findChildren(gb.GiftList) if not x.isHidden()),
                len(gifts.of_draft(c.session)))
    lst = c.pages[c.step].list
    lst.open_card("buy_ability").buttons["gift"].click()
    kit.settle()
    lst.choose_part("bought")
    kit.settle()
    first = seen()
    click(c, "gifts")
    b = next(x for x in c.pages[c.step].findChildren(QPushButton) if str(x.property(cw.FOCUS)).startswith("gift_remove_"))
    b.click()
    kit.settle()
    return first, seen()


@S.case("points", "training and money from the GM by the small window", (1300, 70, ["for the song"]))
def _():
    _w, c = window("points")
    step(c, "training")
    points(c, "training", 300, "for the song")
    step(c, "things")
    points(c, "money", 50)
    ch = c.session.character
    return ch.training, ch.coins, [g.note for g in gifts.of_draft(c.session) if g.note]


@S.case("create", "the question names the gifts, the note keeps them; the hero has them and no button of a gift, nor has the "
                  "preview, in the full window and in Lite", (True, True, 11, 0, 0, False))
def _():
    w, c = window("create")
    step(c, "training")
    c.session.dispatch("gift", do="buy_ability", params={"name": "str"})
    c.session.change(name="Gifted")
    asked = []
    c.ask_choice = lambda text, choices, back="": asked.append(text) or "create"
    assert c.create()
    kit.settle()
    ch = w.session.character
    notes = [n for n in getattr(ch, STORY) if n.name == w.tr("gift.note")]
    full = 0
    tabs = w.blocks["tabs"]
    for tab in list(tabs.tabs):
        tabs.select(tab)
        kit.settle(1)
        full += len(gift_buttons(w))
    w.session.set_editor_mode(True)
    w.character_changed()
    kit.settle()
    return (w.tr("stat.str") in asked[0], len(notes) == 1 and w.tr("stat.str") in notes[0].text, ch.ability("str").base,
            full, len(gift_buttons(w)), hasattr(ch, "gifts"))


@S.case("editor", "the sheet editor has both grades by their words", ("medium", "tower", True))
def _():
    s, w = strong("editor")
    s.set_editor_mode(True)
    dlg = open_form(w, "sheet", title="x")
    texts = [b.itemText(i) for b in dlg.findChildren(QComboBox) for i in range(b.count())]
    assert s.dispatch("edit_sheet", armor_grade="medium", shield_grade="tower").ok
    return s.character.armor_grade, s.character.shield_grade, w.tr("creation.armor_grade.medium") in texts


@S.case("row", "the row of a group: the list only in the editor mode; a level is set, nothing is paid", (0, 6, True))
def _():
    s, w = strong("row")
    assert s.dispatch("buy_weapon_grade", wid=FIST).ok
    w.character_changed()
    before = len(training(w).mastery.levels)
    s.set_editor_mode(True)
    w.character_changed()
    kit.settle()
    panel = training(w).mastery
    left, combo = s.character.training, panel.levels[FIST]
    combo.setCurrentIndex(combo.findData(6))
    combo.activated.emit(combo.currentIndex())
    kit.settle()
    return before, mst.level(s.character, FIST), s.character.training == left


@S.case("top", "a skill at its limit: the button with the gift stays, grey, and says why (it was gone, and the next press hit the menu "
        "of the row)", (False, True))
def _():
    _w, c = window("top")
    step(c, "training")
    name = c.session.character.skills[0].name
    assert c.session.dispatch("gift", do="buy_skill_rank", params={"name": name}).ok
    kit.settle()
    row = next(r for r in creation_rows._skills(c.tr, c.session) if r.gift[1]["name"] == name)
    b = gb.of_purchase(c.tr, c, c.session, *row.given(), run=lambda *a, **k: None)
    return b.isEnabled(), bool(b.toolTip()) and row.plus is None


@S.case("undo", "Ctrl+Z and the button in the creation: the gift that was removed is back, then it was never given",
        ([1, 0, 1, 0], [True, False]))
def _():
    from PySide6.QtCore import Qt
    from PySide6.QtTest import QTest
    _w, c = window("undo")
    step(c, "training")
    out = []
    r = c.session.dispatch("gift", do="buy_ability", params={"name": "str"})
    assert r.ok
    kit.settle()
    out.append(len(c.session.steps()))
    can = [c.undo_button.isEnabled()]
    c.session.remove(c.session.steps()[0]["key"])
    out.append(len(c.session.steps()))
    c.activateWindow()
    kit.settle()
    QTest.keyClick(c, Qt.Key_Z, Qt.ControlModifier)
    kit.settle()
    out.append(len(c.session.steps()))
    c.undo_button.click()
    kit.settle()
    out.append(len(c.session.steps()))
    return out, can + [c.undo_button.isEnabled()]


if __name__ == "__main__":
    sys.exit(S.run())
