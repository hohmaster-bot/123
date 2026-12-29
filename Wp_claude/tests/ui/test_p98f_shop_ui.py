"""Queue task 60 B: "Sell" and "Repair" in the card of a thing, through the window: the sum on the button, one undo step, the question, the
typed sum. By hand: leather armor 20: 4 and 2. ASCII only. Run: python Wp_claude/tests/ui/test_p98f_shop_ui.py"""
import os
import sys
from dataclasses import replace

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "core"))
from _runner import Suite  # noqa: E402

import _ns_kit as nsk  # noqa: E402

from wp.app import ui_data  # noqa: E402
from wp.model.character import Item, Usage  # noqa: E402

S = Suite("test_p98f_shop_ui")
KEPT = []


def bag(**change):
    """An empty hero with 10 of money and a leather armor (5 of its HP lost); the card of the armor is open."""
    if not KEPT:
        s, w = nsk.window("empty")
        assert s.dispatch("catalog_add", **ui_data.take_params(s, "armor_shields", "leather_armor")).ok
        KEPT.extend((s, w, s.character))
    s, w, start = KEPT
    it = start.items[-1]
    worn = replace(it, **dict({"hp_current": it.hp - 5}, **change))
    s.character = replace(start, coins=10, items=start.items[:-1] + (worn,))
    w.answer, w.answer_text = True, ""
    w.blocks["tabs"].select("inventory")
    w.character_changed()
    nsk.settle(1)
    p = w.blocks["tabs"].pages["inventory"]
    return s, w, p, p.open_card(p.item_of(worn.iid)), worn.iid


def have(s, iid):
    return next((i for i in s.character.items if i.iid == iid), None)


@S.case("sell", "the button says 4; a press: money 14, no thing, nothing asked; ONE undo brings back both", (True, 14, None, 0, 10, True))
def _():
    s, w, _p, card, iid = bag()
    text, asked = card.buttons["sell"].text(), len(w.messages)
    card.buttons["sell"].click()
    out = (": 4" in text, s.character.coins, have(s, iid), len(w.messages) - asked)
    s.undo()
    return out + (s.character.coins, have(s, iid) is not None)


@S.case("repair", "the button says 2; a press: money 8, the HP are full, the button is gone; one undo", (True, 8, True, False, 10, True))
def _():
    s, w, p, card, iid = bag()
    text = card.buttons["repair"].text()
    card.buttons["repair"].click()
    full = have(s, iid).hp_current == have(s, iid).hp
    out = (": 2" in text, s.character.coins, full, "repair" in p.open_card(p.item_of(iid)).buttons)
    s.undo()
    return out + (s.character.coins, have(s, iid).hp_current == have(s, iid).hp - 5)


@S.case("charges", "with charges: asked; no = nothing happens", (1, 10, True))
def _():
    s, w, _p, card, iid = bag(usage=Usage(2, 3, "manual"))
    w.answer, asked = False, len(w.messages)
    card.buttons["sell"].click()
    return len(w.messages) - asked, s.character.coins, have(s, iid) is not None


@S.case("no price", "an own thing: the button ends with dots and asks for the sum; 7 typed: 17; closed = nothing", (True, 10, 17))
def _():
    s, w, p, _card, _iid = bag()
    s.character = replace(s.character, items=s.character.items + (Item(iid="own", name="Own", source="own"),))
    w.character_changed()
    b = p.open_card(p.item_of("own")).buttons["sell"]
    b.click()
    closed = s.character.coins
    w.answer_text = "7"
    p.open_card(p.item_of("own")).buttons["sell"].click()
    return b.text().endswith("..."), closed, s.character.coins


if __name__ == "__main__":
    sys.exit(S.run())
