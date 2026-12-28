"""Package 94 B.10: the card of a number: every number of the sheet has one; in the editor mode its fields are alive: a number typed
over, "+ Bonus" with a condition, the cross, "as the rules say"; every change is one undo.
Run: python Wp_claude/tests/ui/test_p94_card.py"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "core"))
import _ns_kit as nsk  # noqa: E402
from _runner import Suite  # noqa: E402

from wp.ui.sources_dialog import open_sources  # noqa: E402

S = Suite("test_p94_card")
NUMBERS = ("fort", "ref", "will", "initiative", "cmb", "cmd", "speed", "ac:2", "attack_melee", "attack_ranged",
           "ability:str", "ability:cha", "morale", "pain", "ot", "load", "hp_max", "balance_max", "spirit_max", "skill:perception")


def total(s, number):
    return s.view("sources", number=number)["total"]


@S.case("all", "a card for every number, with a name, a sum and its rows; no window of the former kind", [])
def _():
    _s, w = nsk.window("clementine", fight=True)
    bad = []
    for n in NUMBERS:
        try:
            c = open_sources(w, n)
            if type(c).__name__ != "Card":
                bad.append((n, type(c).__name__))
            c.close()
        except Exception as e:  # noqa: BLE001 - the list says which
            bad.append((n, repr(e)))
    return bad


@S.case("play", "without the editor mode nothing can be changed there", (False, False))
def _():
    _s, w = nsk.window("clementine")
    c = open_sources(w, "fort")
    return "change" in c.buttons, any(k.startswith("row:") for k in c.fields)


def editing(number="fort"):
    s, w = nsk.window("clementine", editor=True)
    c = open_sources(w, number)
    c.buttons["change"].click()
    nsk.settle(3)
    return s, w, w.card


@S.case("over", "a row typed 2 higher: the sum is 2 higher, one undo takes it back", (2, 1, 0))
def _():
    s, _w, c = editing()
    was, steps = total(s, "fort"), len(s._undo)
    f = c.fields["row:0"]
    f.setText(str(int(f.text().replace("\u2212", "-")) + 2))
    f.editingFinished.emit()
    nsk.settle(3)
    now, made = total(s, "fort"), len(s._undo) - steps
    s.undo()
    return now - was, made, total(s, "fort") - was


@S.case("twice", "the same row typed over twice (+2, then +3): one row of the hand with +5", (5, 1))
def _():
    s, w, c = editing()
    was = total(s, "fort")
    for more in (2, 3):
        f = c.fields["row:0"]
        f.setText(str(int(f.text().replace("\u2212", "-")) + more))
        f.editingFinished.emit()
        nsk.settle(3)
        c = w.card
        if "row:0" not in c.fields:
            c.buttons["change"].click()
            nsk.settle(3)
            c = w.card
    return total(s, "fort") - was, len([r for r in s.character.source_rows if r.number == "fort"])


@S.case("bonus", "+3 always; then the cross; the sum of before", (3, 0))
def _():
    s, w, c = editing()
    was = total(s, "fort")
    c.buttons["add"].click()
    nsk.settle(3)
    w.card.fields["amount"].setText("+3")
    w.card.buttons["save"].click()
    nsk.settle(3)
    more = total(s, "fort") - was
    if not any(k.startswith("drop:") for k in w.card.buttons):
        open_sources(w, "fort").buttons["change"].click()
        nsk.settle(3)
    next(b for k, b in w.card.buttons.items() if k.startswith("drop:")).click()
    nsk.settle(3)
    return more, total(s, "fort") - was


@S.case("when", "+4 against poison: the sum stays, the card in play has a button that throws with it", (0, True))
def _():
    s, w, c = editing()
    was = total(s, "fort")
    c.buttons["add"].click()
    nsk.settle(3)
    w.card.fields["amount"].setText("4")
    w.card.fields["when"].setText("poison")
    w.card.buttons["save"].click()
    nsk.settle(3)
    s.set_editor_mode(False)
    nsk.settle(3)
    c = open_sources(w, "fort")
    return total(s, "fort") - was, any(k.startswith("when:") and "poison" in b.text() for k, b in c.buttons.items())


@S.case("rules", "\"as the rules say\" takes every change of the hand away", 0)
def _():
    s, w, c = editing()
    was = total(s, "fort")
    f = c.fields["row:0"]
    f.setText(str(int(f.text().replace("\u2212", "-")) + 5))
    f.editingFinished.emit()
    nsk.settle(3)
    open_sources(w, "fort").buttons["change"].click()
    nsk.settle(3)
    w.card.buttons["rules"].click()
    nsk.settle(3)
    return total(s, "fort") - was


if __name__ == "__main__":
    sys.exit(S.run())
