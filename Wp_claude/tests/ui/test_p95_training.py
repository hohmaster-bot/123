"""Package 95.6: "Training" and "Downtime" of the new screen. By hand (RULES/training.md): a characteristic costs 150 x max(1, the new modifier); a
reaction 200 x the new number; an armor grade 250; attention: the least is 2, a course +1. ASCII only. Run: python
Wp_claude/tests/ui/test_p95_training.py"""
import os
import sys
from dataclasses import replace

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "core"))
from _runner import Suite  # noqa: E402

import _ns_kit as nsk  # noqa: E402
from PySide6.QtCore import QEvent, QPointF, Qt  # noqa: E402
from PySide6.QtGui import QMouseEvent  # noqa: E402

from wp.app import actions  # noqa: E402
from wp.app import purchases as pu  # noqa: E402
from wp.app import training_lines as tln  # noqa: E402
from wp.core.injuries import Injury  # noqa: E402
from wp.ui.tab_training import GROUPS  # noqa: E402

S = Suite("test_p95_training")
KEPT = []


def page(tab="training", **fields):
    """The ranger (16 strength, one reaction, no armor grade) with these fields; the tab is open."""
    if not KEPT:
        s, w = nsk.window("full_ranger")
        KEPT.extend((s, w, s.character))
    s, w, start = KEPT
    s.character = replace(start, **dict({"training": 1000}, **fields))
    if w.expanded:
        w.expand_block(None)
    w.blocks["tabs"].select(tab)
    w.character_changed()
    nsk.settle(2)
    p = w.blocks["tabs"].pages[tab]
    if hasattr(p, "picks"):
        p.picks.clear()
        p.find.clear()
        p.locked_button.setChecked(False)
        p._show()
        nsk.settle(1)
    return s, w, p


@S.case("row", "strength 16 -> 17 for 450, the price is the button; a press buys at once and one undo takes it back", ("16 \u2192 17", "450", 17, 550, 16, 1000))
def _():
    s, _w, p = page()
    k = p.kept["buy_ability"]
    said, price = k["change"].full, k["buy"].text()
    k["buy"].click()
    now = s.character.abilities["str"].base, s.character.training
    s.undo()
    return (said, price) + now + (s.character.abilities["str"].base, s.character.training)


@S.case("short", "too little training: the price stays, the button is grey and says what there is and what it takes", ("400", False, True, True))
def _():
    s, w, p = page(training=300)
    b = p.kept["buy_reaction"]["buy"]
    return b.text(), b.isEnabled(), "300" in b.toolTip() and "400" in b.toolTip(), b.toolTip() == w.tr("ns.train.short", have=300, need=400)


@S.case("no-row", "what cannot be bought at all has no row (HP at the cap, magic of a hero without it, a seed to sprout); 'show locked' shows it",
        ([False, False, False], True))
def _():
    _s, _w, p = page()
    there = [x in p.kept for x in ("buy_hp", "learn_spell", "sprout_seed")]
    p.locked_button.click()
    return there, "buy_hp" in p.kept and "learn_spell" in p.kept


@S.case("all", "every purchase of the former table has its place here", [])
def _():
    old, new = {x for _g, ids in GROUPS for x in ids}, {x for _g, ids in tln.GROUPS for x in ids}
    return sorted((old | {x["id"] for x in pu.ITEMS}) - new)


@S.case("choice", "another characteristic: its own numbers; the choice stays after the purchase", (True, "con", 1))
def _():
    s, w, p = page()
    was = s.character.abilities["con"].base
    p.kept["buy_ability"]["choice"].click()
    six = len(w.card.buttons) == 6
    w.card.buttons["con"].click()
    p.kept["buy_ability"]["buy"].click()
    return six, p.shown_lines["buy_ability"].value, s.character.abilities["con"].base - was


@S.case("language", "a language: first the name, then the price; it is learnt", (False, True, True))
def _():
    s, w, p = page()
    before = p.kept["buy_language"]["buy"].isEnabled()
    p.kept["buy_language"]["choice"].click()
    w.card.fields["name"].setText("Elvish")
    w.card.buttons["ok"].click()
    b = p.kept["buy_language"]["buy"]
    ready = b.isEnabled()
    b.click()
    return before, ready, "Elvish" in [x.name for x in s.character.languages]


@S.case("card", "the name opens the card: the modifier, what is left, one main button", (True, "550", ["buy"]))
def _():
    _s, w, p = page()
    p.kept["buy_ability"]["name"].click()
    rows = dict(w.card.rows)
    return w.tr("ns.train.mod") in rows, rows[w.tr("ns.train.left")], list(w.card.buttons)


@S.case("whole", "over the whole window: the groups as buttons, the list, the card at the right; its main button buys", (True, ["buy_armor_grade"], "light", False))
def _():
    s, w, p = page()
    p.toggle_expand()
    nsk.settle(2)
    p.chip_buttons["gear"].click()
    p.kept["buy_armor_grade"]["name"].click()
    seen = p.side.isVisible() and p.chips.isVisible() and "buy_reaction" not in p.kept
    key = [p.picked]
    p.side.buttons["buy"].click()
    got = s.character.armor_grade
    p.toggle_expand()
    nsk.settle(2)
    return seen, key, got, p.side.isVisible()


@S.case("fold", "a group folds and says how many rows it holds; the hero remembers", (False, True, True))
def _():
    _s, _w, p = page()
    p.kept["group:stats"].click()
    gone, words = "buy_ability" in p.kept, p.kept["group:stats"].text()
    p.kept["group:stats"].click()
    return gone, words.endswith("2"), "buy_ability" in p.kept


@S.case("width", "no sideways scrolling, no cut button at 1366", (0, []))
def _():
    _s, w, p = page()
    cut = [b.text() for k in p.kept.values() if isinstance(k, dict) for key, b in k.items() if key in ("name", "buy") and b.cut()]
    return w.blocks["tabs"].areas["training"].horizontalScrollBar().maximum(), cut


HURT = dict(attention=4, trauma=12, ov=2, comfort_current=6)


@S.case("downtime", "every exchange of attention and comfort at once without scrolling; healing only with an injury", ([], ["attention_str_heal"], 0))
def _():
    want = [a["id"] for a in actions.of("downtime") if a["group"] != "cycle"]
    _s, _w, p = page("downtime", injuries=(Injury("arm", "light", 0, jid="a"),), **HURT)
    first, bar = [x for x in want if x not in p.kept], p.area.verticalScrollBar().maximum()
    _s, _w, p = page("downtime", injuries=(), **HURT)
    return first, [x for x in want if x not in p.kept], bar


@S.case("press", "pain 12 -> 10 for one attention (the least 2); with a course 12 -> 9", (True, 10, 3, True))
def _():
    s, _w, p = page("downtime", **HURT)
    said = p.kept["attention_str_ot"]["text"].full.startswith("12 \u2192 10")
    p.kept["attention_str_ot"]["do"].click()
    got = s.character.trauma, s.character.attention
    s, _w, p = page("downtime", **HURT)
    p.kept["attention_str_ot"]["course"].click()
    return (said,) + got + (p.kept["attention_str_ot"]["text"].full.startswith("12 \u2192 9"),)


@S.case("none", "no attention left: the button is grey with the reason", (False, True))
def _():
    _s, _w, p = page("downtime", **dict(HURT, attention=0))
    b = p.kept["attention_str_ot"]["do"]
    return b.isEnabled(), bool(b.toolTip())


@S.case("ask", "the end of the cycle: the first press asks (what burns), a press beside takes it back, the second one does it", (2, True, False, 2, 0))
def _():
    s, w, p = page("downtime", **HURT)
    b = p.ends["end_cycle"]
    b.click()
    first, red = s.character.ov, b.armed and b.text() == w.tr("ns.down.ask_cycle", n=2)
    at = QPointF(2, 2)
    nsk.kit.QAPP.sendEvent(p.inner, QMouseEvent(QEvent.MouseButtonPress, at, at, Qt.LeftButton, Qt.LeftButton, Qt.NoModifier))
    back, still = b.armed, s.character.ov
    b.click()
    b.click()
    return first, red, back, still, s.character.ov


@S.case("only-here", "attention is spent only in 'Downtime': the base has no such rows", False)
def _():
    _s, _w, p = page("base")
    return p.downtime.isVisible()


if __name__ == "__main__":
    sys.exit(S.run())
