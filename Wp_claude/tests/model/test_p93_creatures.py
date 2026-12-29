"""Package 93 4.1 (RULES/summons.md "Playing a creature"). Owner: "all creatures have actions like a player: 3 actions and 1 reaction".
Numbers by hand. Run: python Wp_claude/tests/model/test_p93_creatures.py"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "core"))
from _runner import Suite  # noqa: E402

from wp.app import creature_rolls as cr_  # noqa: E402
from wp.commands import dispatch  # noqa: E402
from wp.i18n import i18n  # noqa: E402
from wp.model import summons as sm  # noqa: E402
from wp.model.character import Character  # noqa: E402

S = Suite("test_p93_creatures")
HAWK = {"name": "Hawk", "tier": "simple", "hp_max": "4", "attacks": [{"name": "Claw", "bonus": "5", "damage": "1d3"}]}
DATA = os.path.join(HERE, "..", "..", "..", "wp", "catalog", "data")


def fight(card):
    ch = dispatch(Character(), "create_creature", fields=dict(card)).state
    return dispatch(ch, "start_combat").state


def head(ch):
    return sm.view(ch)["creatures"][0]["head"]


def left(ch):
    h = head(ch)
    return h["actions"], h["reactions"], h["attacks_made"], ch.actions_current


def _simple():
    ch, seen = fight(HAWK), []
    seen.append(left(ch))
    ch = dispatch(ch, "creature_attack", cid="cr1", attack=0).state
    seen.append(left(ch))
    r = dispatch(ch, "creature_attack", cid="cr1", attack=0, free=True)
    seen.append(left(r.state) + (r.info["penalty"], r.info["reactions"]))
    again = dispatch(r.state, "creature_attack", cid="cr1", attack=0, free=True)
    seen.append(left(again.state) + (bool(again.info.get("warnings")),))
    seen.append(left(dispatch(again.state, "tick").state))
    return seen


# 3 and 1; an attack takes one of its own; a free one its reaction, outside the row; a second free one is warned; both are back
S.case("simple", "a simple creature plays with 3 actions and 1 reaction of its own, the owner's stay",
       [(3, 1, 0, None), (2, 1, 1, None), (2, 0, 1, None, 0, 0), (2, 0, 1, None, True), (3, 1, 0, None)])(_simple)


def _own():
    a = head(fight(dict(HAWK, actions=2, reactions=2)))
    none = dispatch(fight(dict(HAWK, actions=0, reactions=0)), "creature_attack", cid="cr1", attack=0).state
    return (a["actions_max"], a["reactions_max"]), (head(none)["reactions_max"], none.actions_current)


S.case("own number", "a number of the card wins; 0 actions = the owner pays (3 - 1 = 2)", ((2, 2), (0, 2)))(_own)


def _by_hand():
    ch = dispatch(fight(HAWK), "set_creature_reactions", cid="cr1", left=0).state
    return head(ch)["reactions"], head(dispatch(ch, "set_creature_reactions", cid="cr1", left=1).state)["reactions"], \
        head(dispatch(ch, "end_combat").state)["reactions"]


S.case("by hand", "a dot spends it and gives it back; the end of the combat too", (0, 1, 1))(_by_hand)


def _throw():
    ch = dispatch(fight(HAWK), "creature_attack", cid="cr1", attack=0).state
    block = sm.view(ch)["creatures"][0]
    tr = lambda key, **kw: i18n.t(key, "en", **kw)                         # noqa: E731
    return cr_.strike(tr, block, 0).text.split(" ")[1], cr_.strike(tr, block, 0, free=True).text.split(" ")[1]


# the second attack 5 - 5 = 0, a free one +5
S.case("throw", "the free attack is thrown without the penalty of the row", ("1d20cs>20", "1d20cs>20+5"))(_throw)


def shipped():
    """{(file or ability, name): (actions, reactions, shown)} of every creature the program ships."""
    out = {}

    def walk(o, where):
        if isinstance(o, dict):
            for c in o.get("creatures") or ():
                if isinstance(c, dict):
                    add(o["id"], c)
            for v in o.values():
                walk(v, where)
        elif isinstance(o, list):
            for v in o:
                walk(v, where)

    def add(where, e):
        cr = sm.from_entry(e, "cr1")
        out[where, e["name"]] = (sm.actions_max(Character(), cr), sm.reactions_max(Character(), cr), sm.acts(Character(), cr))
    for folder, _dirs, files in os.walk(DATA):
        for f in files:
            if f.endswith(".json"):
                with open(os.path.join(folder, f), encoding="utf-8") as fh:
                    d = json.load(fh)
                if f == "summon_templates.json":
                    for e in d["entries"]:
                        add(e["id"], e)
                else:
                    walk(d, f)
    return out


def _shipped():
    got = {}
    for (where, _name), v in shipped().items():
        got.setdefault(v, set()).add(where)
    return {k: len(v) for k, v in got.items()}, got[0, 1, False], got[2, 1, True]


# 6 personal drones and the artillery drone are cards; the doll and the scout are moved by the owner's actions; the doll of combat 2
S.case("shipped", "every shipped creature: 3 and 1, or the number of its text",
       ({(3, 1, True): 27, (3, 1, False): 7, (0, 1, False): 2, (2, 1, True): 1}, {"mekh_mine", "mekh_scout"}, {"mekh_doll"}))(_shipped)

if __name__ == "__main__":
    if "--table" in sys.argv:
        for (w, n), v in sorted(shipped().items()):
            print("|".join((w, n) + tuple(str(x) for x in v)))
    sys.exit(S.run())
