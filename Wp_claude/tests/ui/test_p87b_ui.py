"""Package 87A2 B through the window: the switch on its four steps, the mark, the list "level from the GM", the words before
"Create" and the note of the character; the sheet editor and the row of a group in the editor mode.
Run: python Wp_claude/tests/ui/test_p87b_ui.py"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "core"))
from _runner import Suite  # noqa: E402

import _p74_kit as kit  # noqa: E402

from PySide6.QtWidgets import QCheckBox, QComboBox, QLabel, QPushButton  # noqa: E402

from wp.app import creation_view as cv  # noqa: E402
from wp.model import mastery as mst  # noqa: E402
from wp.ui import creation_widgets as cw  # noqa: E402
from wp.ui.creation_window import open_creation  # noqa: E402
from wp.ui.form_dialog import open_form  # noqa: E402
from test_p78b import training  # noqa: E402
from test_p79be import strong  # noqa: E402

S = Suite("test_p87b_ui")
FIST = "unarmed_combat"
STORY = "stories"
TRAINING = cv.STEPS.index("training")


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


def switch(c, on=True):
    by(c, "gm_switch", QCheckBox).setChecked(on)
    kit.settle()


def click(c, focus):
    b = by(c, focus, QPushButton)
    assert b is not None and b.isEnabled(), focus
    b.click()
    kit.settle()


def words(c):
    return [x.text() for x in c.pages[c.step].findChildren(QLabel) if x.isVisibleTo(c)]


@S.case("where", "the switch: race, class, training and things have it, off at the start", (["race", "class", "training", "things"], []))
def _():
    _w, c = window("where")
    have, on = [], []
    for i, sid in enumerate(cv.STEPS):
        c.go(i)
        kit.settle()
        box = by(c, "gm_switch", QCheckBox)
        if box is not None:
            have.append(sid)
            if box.isChecked():
                on.append(sid)
    return have, on


@S.case("group", "a group for nothing, its level by the list, the mark; the switch off: a price again", (4, 1000, True, True, True))
def _():
    w, c = window("group")
    c.go(TRAINING)
    kit.settle()
    switch(c)
    c.pages[TRAINING].open_add("weapons")
    kit.settle()
    click(c, "offer0")
    c.pages[TRAINING].close_add()
    kit.settle()
    wid = next(e.weapon.name for e in c.session.character.weapons if mst.level(c.session.character, e.weapon.name))
    combo = next(x for x in c.pages[TRAINING].findChildren(QComboBox) if str(x.property(cw.FOCUS)).startswith("weapons"))
    combo.setCurrentIndex(combo.findData(4))
    combo.activated.emit(combo.currentIndex())
    kit.settle()
    marked = w.tr("creation.gm.mark") in words(c)
    free = by(c, "weapons0+", QPushButton).text() == "+"
    switch(c, False)
    return (mst.level(c.session.character, wid), c.session.character.training, marked, free,
            by(c, "weapons0+", QPushButton).text() != "+")


@S.case("create", "the question before Create names the gifts, the note keeps them", (True, True))
def _():
    w, c = window("create")
    c.go(TRAINING)
    kit.settle()
    switch(c)
    c.session.dispatch("buy_ability", name="str")
    c.session.change(name="Gifted")
    asked = []
    c.ask_choice = lambda text, choices, back="": asked.append(text) or "create"
    assert c.create()
    head = w.tr("creation.gm.list", list="").strip()
    notes = [n for n in getattr(w.session.character, STORY) if n.name == w.tr("creation.gm.note")]
    return head in asked[0], len(notes) == 1 and w.tr("stat.str") in notes[0].text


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


if __name__ == "__main__":
    sys.exit(S.run())
