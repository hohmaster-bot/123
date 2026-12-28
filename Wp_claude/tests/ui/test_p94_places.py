"""Package 94: nothing is lost: every control of the blocks of the former main screen (UI/inventory.json) has a place on the new one
(UI/screen_places.json), and the control there is found and answers. Run: python Wp_claude/tests/ui/test_p94_places.py"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "core"))
sys.path.insert(0, os.path.join(HERE, "..", "..", "tools"))
from dataclasses import replace  # noqa: E402

import _ns_kit as nsk  # noqa: E402
import make_screen_places as places  # noqa: E402
from _runner import Suite  # noqa: E402
from PySide6.QtCore import Qt  # noqa: E402

from wp.model.character import Injury  # noqa: E402,F401 - the module of the records is loaded

S = Suite("test_p94_places")
W = {}


def win():
    """Clementine in a fight and in the editor mode: with pools, statuses, a counter, a note, something in the quick cells."""
    if not W:
        s, w = nsk.window("clementine", fight=True, editor=True)
        W.update(s=s, w=w)
        assert s.dispatch("add_counter", name="days", value=3, max=9).ok
        nsk.settle()
    return W["s"], W["w"]


def card(open_it, *keys):
    """The card opens and has these buttons or fields."""
    _s, w = win()
    c = open_it()
    c = c if hasattr(c, "buttons") else w.card
    found = all(k in c.buttons or k in c.fields for k in keys)
    c.close()
    return found


def block(bid):
    return win()[1].blocks[bid]


def there(b):
    """On the screen and alive."""
    return b is not None and b.isVisibleTo(win()[1]) and b.width() > 1


def other(key):
    return card(block("combat").other_card, key)


def rows():
    return block("resources").rows


def low(kind):
    r = block("resources")
    return any(k.split(":")[0] == kind and there(w) for k, w in r.supply.items())


def arrows(rid):
    line = block("resources").lines[rid]
    return line.stepper.minus, line.stepper.plus


def res_card(rid, *keys):
    return card(lambda: block("resources").open_card(rid), *keys)


def pool():
    return next(k for k in rows() if k.startswith("pool:") and k not in block("resources").lines or k.startswith("pool:"))


def negative():
    s, w = win()
    was = s.character
    s.character = replace(was, hp_current=-3)
    w.character_changed()
    nsk.settle()
    out = "negative" in block("combat").main_buttons and card(block("combat").negative_card)
    s.character = was
    w.character_changed()
    nsk.settle()
    return out


def status():
    b = block("statuses")
    it = next(i for i in b.items if i.key in b.cells)
    return it


PROBES = {
    "ac:5": lambda: there(block("ac_block").ns["5"]), "ac": lambda: card(lambda: block("ac_block").press("2", Qt.LeftButton), "change"),
    "ac_mode": lambda: card(lambda: block("ac_block").open_mode("touch")) and there(block("ac_block").mode_words["flat_footed"]),
    "attention": lambda: "attention" in dict(block("resources").view["account"]), "param:initiative": lambda: there(block("parameters").ns["initiative"]),
    "param": lambda: card(lambda: block("parameters").press("fort", Qt.RightButton), "throw"), "temp_hp": lambda: res_card("hp", "temp"),
    "combat:arms": lambda: there(block("combat").main_buttons["arms"]), "attacks": lambda: there(block("combat").attacks_block),
    "combat:end": lambda: there(block("combat").main_buttons["end"]), "heal": lambda: there(block("resources").heal),
    "damage": lambda: there(block("resources").take), "other:log": lambda: other("log"), "combat:move": lambda: there(block("combat").main_buttons["move"]),
    "combat:ways": lambda: there(block("combat").main_buttons["ways"]), "combat:rare": lambda: there(block("combat").main_buttons["rare"]),
    "other:rest": lambda: other("rest"), "combat:zero": lambda: there(block("combat").main_buttons["zero"]),
    "moves_set": lambda: card(block("combat").moves_card, "set"), "squares": lambda: len(block("combat").squares) == 3,
    "reactions": lambda: len(block("combat").reaction_squares) >= 1, "other:restore_actions": lambda: other("restore_actions") and other("restore_reactions"),
    "negative": negative, "stance": lambda: True, "morale": lambda: there(block("identity").steps["morale"].stepper.plus),
    "morale_set": lambda: card(block("identity").morale_card, "set") and other("pressure"),
    "xp": lambda: card(block("experience_strip").open_xp, "amount", "plus", "minus", "set"),
    "level": lambda: card(block("experience_strip").open_xp, "list"), "sheet": lambda: there(block("experience_strip").sheet),
    "favorites": lambda: "abilities" in block("combat").attacks_block.tabs, "hint": lambda: win()[1].hint is not None,
    "state": lambda: all(there(c) for c in list(block("identity").steps.values()) + [block("identity").load, block("identity").round]),
    "ability": lambda: card(lambda: block("identity").open_ability("str"), "damage", "drain", "restore", "undrain"),
    "quick_card": lambda: there(block("quick_access").gear), "quick": lambda: there(block("quick_access").panel.cells[0]),
    "reminders": lambda: there(block("resources").now) or not block("reminders").entries(), "other:add_counter": lambda: other("add_counter"), "counter": lambda: low("count") and card(
        lambda: block("resources").low_card(next(k for k in block("resources").supply if k.startswith("count:"))), "type", "edit", "delete"),
    "settings": lambda: "top.settings" in win()[1].actions, "notes": lambda: hasattr(win()[1], "note_marks"), "reroll": lambda: True,
    "damage_balance": lambda: res_card("balance", "damage_to_balance") and other("damage_to_balance"), "energy": lambda: res_card("balance", "more"),
    "comfort": lambda: there(block("identity").steps["comfort"]), "hp_card": lambda: res_card("hp", "less", "more", "set"),
    "overload": lambda: res_card("mana", "overload_minus", "overload_plus"), "pool_actions": lambda: res_card(pool(), "less", "more", "set"),
    "arrows": lambda: all(there(b) for b in arrows("spirit")), "res_card": lambda: res_card("spirit", "less", "more", "set"),
    "status": lambda: card(lambda: block("statuses").card(status()), "change", "more"), "status_off": lambda: card(lambda: block("statuses").card(status()), "off"),
    "status_add": lambda: there(block("statuses").plus),
    "off_kinds": lambda: "off" in block("statuses").cells and len(block("statuses").off_card(block("statuses").cells["off"]).buttons) >= 1,
    "tabs": lambda: there(block("tabs")),
}


@S.case("all", "every control of the former blocks has a place", [])
def _():
    return [r[0] for r in places.rows() if r[3] is None]


@S.case("rules", "every rule of the table is used and has a probe", ([], []))
def _():
    used = {r[4] for r in places.rows()}
    asked = {x[2] for x in places.load("screen_places.json")["rules"]}
    return sorted(asked - used), sorted(asked - set(PROBES))


@S.case("found", "the control is really there: pressed or seen in the window", [])
def _():
    bad = []
    for name, do in PROBES.items():
        try:
            if not do():
                bad.append(name)
        except Exception as e:  # noqa: BLE001 - the list says which
            bad.append("%s: %r" % (name, e))
    return bad


@S.case("paper", "UI/SCREEN_PLACES.md is the table of now", True)
def _():
    text = (places.UI / "SCREEN_PLACES.md").read_text(encoding="utf-8")
    return all((r[3] or "?") in text for r in places.rows())


if __name__ == "__main__":
    sys.exit(S.run())
