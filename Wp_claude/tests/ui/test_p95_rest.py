"""Package 95, the rest: money and food as numbers between arrows, the lamps beside metamagic, "Onto a wheel", the form of an own entry (C12, point 8).
ASCII only. Run: python Wp_claude/tests/ui/test_p95_rest.py"""
import os
import sys
from dataclasses import replace

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "core"))
from _runner import Suite  # noqa: E402

import _ns_kit as nsk  # noqa: E402
from PySide6.QtWidgets import QComboBox, QLineEdit, QPlainTextEdit  # noqa: E402

from wp.app import create as cr  # noqa: E402
from wp.app import radial_data as rd  # noqa: E402
from wp.app import throw_rows as tw  # noqa: E402
from wp.app import ui_data  # noqa: E402
from wp.ui import form_dialog  # noqa: E402
from wp.ui.create_dialog import open_view  # noqa: E402

S = Suite("test_p95_rest")
EDGE = 24                              # px: the scroll bar and the frame of the form
KEPT = {}


def hero(name, tab):
    if name not in KEPT:
        for k in list(KEPT):
            KEPT.pop(k)
        s, w = nsk.window(name)
        KEPT[name] = (s, w, s.character)
    s, w, start = KEPT[name]
    s.character = start
    w.blocks["tabs"].select(tab)
    w.character_changed()
    nsk.settle(2)
    return s, w, w.blocks["tabs"].pages[tab]


@S.case("money", "the arrows change the money by 1, the card takes a number with a part, words are refused; one undo each", (21, 12.5, 12.5, 21))
def _():
    s, w, p = hero("full_ranger", "inventory")
    s.character = replace(s.character, coins=20)
    p.money.plus.click()
    one = s.character.coins
    p.type_money()
    w.card.fields["n"].setText("12,5")
    w.card.buttons["save"].click()
    typed = s.character.coins
    p.type_money()
    w.card.fields["n"].setText("many")
    w.card.buttons["save"].click()
    still = s.character.coins
    s.undo()
    return one, typed, still, s.character.coins


@S.case("food", "food: +1 by the arrow, not below 0; the card takes the number and the weight of one", (1, 0, (4, 0.5), True))
def _():
    s, w, p = hero("full_ranger", "inventory")
    s.character = replace(s.character, food_count=0)
    p.food.plus.click()
    one = s.character.food_count
    p.food.minus.click()
    p.set_food(-1)
    none = s.character.food_count
    p.type_food()
    w.card.fields["n"].setText("4")
    w.card.fields["w"].setText("0,5")
    w.card.buttons["save"].click()
    return one, none, (s.character.food_count, s.view("items")["gear"]["food"][1]), "2" in p.food.name.full


@S.case("former", "the former lines of the money are out of sight; the page is not wider than its place", (False, 0))
def _():
    _s, w, p = hero("full_ranger", "inventory")
    return p.wealth.isVisible(), w.blocks["tabs"].areas["inventory"].horizontalScrollBar().maximum()


@S.case("wheel", "'Onto a wheel' of a spell: a new wheel holds it; a second press takes it off; the shipped spells wheel stays", ([1], [0], True))
def _():
    s, w, p = hero("wizard20", "spells")
    sp = s.character.spells[0]
    p.card(sp, None)
    w.answer_text = "Mine"
    w.card.buttons["circle"].click()
    before = {m["id"] for m in rd.menus(s)}
    w.card.buttons["new"].click()
    mine = lambda: [m for m in rd.menus(s) if m["id"] not in before]      # noqa: E731
    first = [len([c for c in m["items"] if c["id"] == sp.spid]) for m in mine()]
    p.card(sp, None)
    w.card.buttons["circle"].click()
    lit = w.card.buttons[mine()[0]["id"]].isChecked()
    w.card.buttons[mine()[0]["id"]].click()
    return first, [len(m["items"]) for m in mine()], lit


@S.case("lamps", "an ability that goes with the next cast is a lamp beside metamagic; its press is the tick of that cast", (True, True, False, False))
def _():
    s, w, p = hero("wizard20", "spells")
    r = s.dispatch("add_own_ability", title="More DC", mode="permanent")
    assert r.ok
    f = s.character.feats[-1]
    from wp.model.class_types import ClassActive
    s.character = replace(s.character, feats=s.character.feats[:-1] + (replace(f, actives=(ClassActive(aid="x", name="+1 DC", **TICK),)),))
    w.character_changed()
    nsk.settle(1)
    there = list(p.lamps)
    if not there:
        return (False,) * 4
    b = p.lamps[there[0]]
    same_row = p.before.indexOf(b) >= 0
    b.click()
    on = there[0] in tw.ticks_of(s)
    p.lamps[there[0]].click()
    return same_row, on, there[0] in tw.ticks_of(s), p.ticks.isVisible()


@S.case("two buttons", "C12: 'Save and take' is the main one and takes it, 'Only save' only saves; no tick is seen", (True, 1, 0, False))
def _():
    s, w, _p = hero("full_ranger", "inventory")
    many = lambda n: len([i for i in s.character.items if i.name == n])       # noqa: E731
    d = open_view(w, "thing")
    seen = d.take.isVisibleTo(d)
    kind = d.save_button.property("kind") == "primary"
    d.set_text("name", "Rope A")
    d.save_button.click()
    d = open_view(w, "thing")
    d.set_text("name", "Rope B")
    d.only_button.click()
    there = any(e.get("name") == "Rope B" for e in ui_data.catalog_all(s, "items"))
    return kind and there, many("Rope A"), many("Rope B"), seen


@S.case("strip", "C12: the kinds of a thing stand in its form; another one keeps the name", (["base_buff", "consumable", "thing", "worn"], "consumable", "Flask", None))
def _():
    _s, w, _p = hero("full_ranger", "inventory")
    d = open_view(w, "thing")
    d.set_text("name", "Flask")
    kinds = sorted(d.kinds)
    n = d.turn_into("consumable", "", False)
    other = open_view(w, "weapon").kinds
    return kinds, n.view, n.widgets["name"].text(), other


@S.case("edge", "point 8: in every form of an own entry the wide fields end at one right edge; no sideways scrolling; what is rare is folded", ([], [], []))
def _():
    _s, w, _p = hero("full_ranger", "inventory")
    uneven, bars, unfolded = [], [], []
    for view in cr.VIEWS:
        d = open_view(w, view)
        d.show()
        nsk.settle(2)
        main = d.sections["main"]
        ends = {f.mapTo(d, f.rect().topRight()).x() for k in (QLineEdit, QPlainTextEdit, QComboBox) for f in main.findChildren(k)
                if f.isVisible() and not isinstance(f.parentWidget(), QComboBox) and f.parentWidget().layout() is main.form and f.maximumWidth() > d.width()}
        if len(nsk.edges(ends)) > 1:
            uneven.append((view, sorted(ends)))
        need = d.scroll.widget().minimumSizeHint().width()
        small = need > d.screen().availableGeometry().width() * form_dialog.ROOM - EDGE       # the screen without a window is 800 px wide
        if d.scroll.horizontalScrollBar().maximum() and not small:
            bars.append(view)
        if "all" in d.sections and d.sections["all"].body.isVisible():
            unfolded.append(view)
        d.reject()
    return uneven, bars, unfolded


@S.case("lasts", "durations in plain words: '1 minute', not 'minutes: 1' (caster level 6)", [
    "1 \u043c\u0438\u043d\u0443\u0442\u0430", "2 \u0447\u0430\u0441\u0430", "1 \u0440\u0430\u0443\u043d\u0434 \u0437\u0430 \u0443\u0440\u043e\u0432\u0435\u043d\u044c, \u0432\u0441\u0435\u0433\u043e 6 \u0440\u0430\u0443\u043d\u0434\u043e\u0432",
    "\u043c\u0433\u043d\u043e\u0432\u0435\u043d\u043d\u043e"])
def _():
    from wp.app import catalog_words as cw
    s, w, _p = hero("wizard20", "spells")
    return [cw.lasts(w.tr, s.character, x) for x in ("1 minute", "2 hours", "1 round/level", "instantaneous")]


TICK = {"at_cast": {"dc": "1"}}
if __name__ == "__main__":
    sys.exit(S.run())
