"""Package 87A R (owner 2026-12-24; RULES/training.md "Attention course", "Downtime"): the rows of the tab "Downtime"
with one clear button, the course of each exchange, the training table in a narrow tab.
Numbers by hand: Str 16 (+3), Con 10 (+0), Int 10 (+0), Dex 14 (+2), level 1.
Run: python Wp_claude/tests/ui/test_p87d.py"""
import os
import sys
from dataclasses import replace

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "core"))
from _runner import Suite  # noqa: E402

from _p74_kit import settle  # noqa: E402
from test_p86t import hero, page  # noqa: E402

from PySide6.QtCore import QCoreApplication, QEvent, QPoint, QRect  # noqa: E402
from PySide6.QtWidgets import QAbstractScrollArea, QComboBox, QPushButton, QSpinBox  # noqa: E402

from wp.core.injuries import Injury  # noqa: E402
from wp.model import attention as att  # noqa: E402

S = Suite("test_p87d")
WIDTHS = (380, 420, 480, 560, 700, 900, 1100, 1366, 1600)


def numbers(ch, run):
    """What 1 attention gives in every exchange: OT off, heal rating, training, time points, base tenths, quests."""
    full = replace(ch, attention=9, trauma=50, injuries=(Injury("j", "light", 0, jid="j"),))
    r = {x: run(full, cmd, **par) for x, cmd, par in (
        ("ot", "remove_ot_attention", {}), ("heal", "raise_heal_rating", {"injury_id": "j"}),
        ("training", "attention_to_training", {}), ("ov", "convert_attention", {"n": 1}),
        ("base", "attention_to_base_points", {}), ("quests", "attention_quests", {}))}
    return (50 - r["ot"].state.trauma, r["heal"].state.injuries[0].heal_rating - full.injuries[0].heal_rating,
            r["training"].state.training - full.training, r["ov"].state.ov - full.ov,
            r["base"].state.base_points_tenths - full.base_points_tenths, r["quests"].info["quests"])


def run(ch, cmd, **par):
    from wp.commands import dispatch
    return dispatch(ch, cmd, **par)


@S.case("course-own", "a course on OT only (200): OT -4 at Str +3; the healing rating still 3, time points the least 2",
        (True, 200, 4, 3, 2))
def _():
    s, _w, block = hero("d-own")
    p = page(block, "downtime")
    was = s.character.training
    before = numbers(s.character, run)
    p.rows_table.courses["ot"].click()
    settle()
    n = numbers(s.character, run)
    return before[0] == 3 and before[2:] == n[2:], was - s.character.training, n[0], n[1], n[3]


@S.case("course-old", "a character with a common course 1: the numbers stay; shared out to OT it helps OT only; one undo "
        "each", ((4, 4, 3), "1", (4, 3, 2), None, (4, 4, 3)))
def _():
    s, _w, block = hero("d-old", attention_course=1)
    p = page(block, "downtime")
    pick = lambda n: (n[0], n[1], n[3])                       # noqa: E731
    first = pick(numbers(s.character, run))
    from PySide6.QtWidgets import QLabel
    said = "1" if any("1" in x.text() and x.isVisibleTo(p.rows_table) for x in p.rows_table.findChildren(QLabel)) else ""
    p.rows_table.to.setCurrentIndex(p.rows_table.to.findData("ot"))
    p.rows_table.share.click()
    settle()
    shared, gone = pick(numbers(s.character, run)), p.rows_table.share
    s.undo()
    return first, said, shared, gone, pick(numbers(s.character, run))


@S.case("words", "the button says what 1 attention gives, the line under it where the number comes from", (
    ("4", "3 {str} + 1 "), ("2", "2 {least} ({con} +0)"), ("0,4", "0,4 {least} (0 {int})"), True))
def _():
    s, _w, block = hero("d-words", attention_courses={"ot": 1})
    p = page(block, "downtime").rows_table
    tr = page(block, "downtime")._tr
    least = tr("downtime.why.least", n="", stat="", mod="").split()[0]

    def said(aid, cut=None):
        text = p.texts[aid].text().split(". ")[-1]
        for k in ("str", "con", "int"):
            text = text.replace(tr("stat." + k), "{%s}" % k)
        text = text.replace(least, "{least}")
        return p.buttons[aid].text().split()[-1].lstrip("+\u2212"), text[:cut] if cut else text
    return said("attention_str_ot", 12), said("attention_con"), said("attention_int"), \
        p.buttons["attention_str_ot"].isEnabled()


@S.case("grey", "no attention: the buttons are grey and the reason stands in the row in words; the number is still shown",
        (False, True, True))
def _():
    _s, _w, block = hero("d-grey", attention=0)
    p = page(block, "downtime").rows_table
    from wp.commands import CommandError
    e = CommandError("x", "not_enough_attention_have", values=(0, 1))
    from wp.ui.action_table import reason
    word = reason(page(block, "downtime")._tr, block.win, e)
    return p.buttons["attention_str_ot"].isEnabled(), word in p.texts["attention_str_ot"].text(), \
        p.buttons["attention_str_ot"].text().endswith("\u22123")


@S.case("heal", "the healing rating: the injury is chosen in the row; the press raises that one by 3", (0, 3, 1))
def _():
    s, _w, block = hero("d-heal", injuries=(Injury("A", "light", 0, jid="a"),
                                            Injury("B", "light", 0, jid="b")), attention=2)
    p = page(block, "downtime").rows_table
    box = next(b for b in p.findChildren(QComboBox) if b.findData("b") >= 0)
    box.setCurrentIndex(box.findData("b"))
    box.activated.emit(box.currentIndex())
    p.buttons["attention_str_heal"].click()
    settle()
    return tuple(j.heal_rating for j in s.character.injuries) + (s.character.attention,)


def outside(p, area, width):
    """The controls that are not wholly inside the visible width of the tab (or of the table they stand in)."""
    out = []
    port = area.viewport()
    for w in p.findChildren(QPushButton) + p.findChildren(QComboBox) + p.findChildren(QSpinBox):
        if not w.isVisible():
            continue
        holder = w.parentWidget()
        while holder is not None and holder is not port:
            r = QRect(w.mapTo(holder, QPoint(0, 0)), w.size())
            if r.left() < 0 or r.right() >= holder.width():
                out.append((width, w.text() if isinstance(w, QPushButton) else type(w).__name__,
                            type(holder).__name__, r.right(), holder.width()))
                break
            holder = holder.parentWidget()
        if isinstance(w, QPushButton) and w.width() < w.sizeHint().width():
            out.append((width, "cut", w.text(), w.width(), w.sizeHint().width()))
    return out


def widths(tab, **fields):
    _s, _w, block = hero("d-w" + tab, attention_course=2, injuries=(Injury("A long name of an injury", "light", 0, jid="a"),),
                         **fields)
    p = page(block, tab)
    area = p.parentWidget()
    while not isinstance(area, QAbstractScrollArea):
        area = area.parentWidget()
    area.setParent(None)
    bad, tables = [], []
    for width in WIDTHS:
        area.resize(width, 700)
        area.show()
        settle()
        QCoreApplication.sendPostedEvents(None, QEvent.DeferredDelete)      # what a table gave up is really gone
        bad += outside(p, area, width)
        if area.horizontalScrollBar().maximum():
            bad.append((width, "scrolls", area.horizontalScrollBar().maximum()))
        if tab == "training":
            t = p.catalog
            tables.append(t.horizontalScrollBar().maximum() == 0 and not t.isColumnHidden(2))
    area.close()
    return bad[:6], all(tables)


for _tab in ("downtime", "training", "injuries", "base"):
    S.case("width-" + _tab, "380-1600 px: every button of the tab %s inside the visible part, nothing scrolls sideways"
           % _tab, ([], True))(lambda tab=_tab: widths(tab))


@S.case("six", "six exchanges, each with its button of the course; the row 'course of attention' is gone from Downtime",
        (list(att.EXCHANGES), 0))
def _():
    _s, _w, block = hero("d-six")
    p = page(block, "downtime").rows_table
    return list(p.courses), len([k for k in p.keys if "course" in k])


if __name__ == "__main__":
    sys.exit(S.run())
