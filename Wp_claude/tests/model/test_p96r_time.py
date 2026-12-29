"""Queue task 40, point 1 (owner 28 Dec 2026): the price of a cast in a fight = its casting time. Numbers by hand from
RULES/combat.md "The price of a cast": standard 2, a full round 3, one round 4 (3 now, 1 in the next), swift 1, move 1, free 0,
immediate 1 reaction, minutes nothing. Overload = the actions, 0 = 0, the long ones 4 (package 99).
Run: python Wp_claude/tests/model/test_p96r_time.py"""
import json
import os
import sys
from dataclasses import replace

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "core"))
from _runner import ROOT, Suite  # noqa: E402

from wp.commands import dispatch  # noqa: E402
from wp.commands.action_cmds import actions_current  # noqa: E402
from wp.commands.reaction_cmds import reactions_current  # noqa: E402
from wp.core import damage as dm  # noqa: E402
from wp.model import cast_time as ct  # noqa: E402
from wp.model.character import Character, Spell  # noqa: E402

S = Suite("test_p96r_time")


def hero(text, **more):
    ch = replace(Character(), caster="mana", level=5, reactions=2, spells=(Spell("s", "S", 0, casting_time=text, **more),))
    return replace(ch, in_combat=True, balance_current=9, mana=dm.Pool(9, 9))


def spent(text, spell=None, **cast):
    """(actions, reactions, overload, the words) a cast takes in a fight."""
    ch = hero(text, **(spell or {}))
    r = dispatch(ch, "cast_spell", spid="s", **cast)
    words = tuple(w if isinstance(w, str) else w[0] for w in r.info.get("warnings", ()))
    return (actions_current(ch) - actions_current(r.state), reactions_current(ch) - reactions_current(r.state),
            r.state.overload, tuple(w for w in words if w.startswith(("cast_", "reactions_", "actions_"))))


for cid, text, want in (
        ("standard", "1 standard action", (2, 0, 4, ())), ("round", "1 round", (3, 0, 8, ())), ("full", "1 full-round action", (3, 0, 6, ())),
        ("swift", "1 swift action", (1, 0, 2, ())), ("move", "1 move action", (1, 0, 2, ())), ("free", "1 free action", (0, 0, 0, ())),
        ("immediate", "1 immediate action", (0, 1, 0, ())), ("minutes", "10 minutes", (0, 0, 8, ("cast_long",))),
        ("hours", "8 hours", (0, 0, 8, ("cast_long",))), ("rounds", "3 rounds", (3, 0, 8, ("cast_rounds",))),
        ("empty", "", (2, 0, 4, ()))):
    S.case(cid, "a cantrip (overload = twice the actions; the long ones count 4): " + (text or "no casting time"), want)(lambda text=text: spent(text))


@S.case("own", "the number of the spell and the one typed for this cast win over the casting time", ((1, 0), (0, 0)))
def _():
    return spent("1 round", {"actions": 1})[:2], spent("1 immediate action", None, actions=0)[:2]


@S.case("no-reaction", "no reaction left: said, not refused", (0, 0, ("reactions_short",)))
def _():
    ch = hero("1 immediate action")
    ch = dispatch(ch, "spend_reaction", n=reactions_current(ch)).state
    r = dispatch(ch, "cast_spell", spid="s")
    return actions_current(ch) - actions_current(r.state), reactions_current(r.state), tuple(w[0] for w in r.info["warnings"])


@S.case("peace", "outside a fight nothing is spent and nothing is said", (None, None, ()))
def _():
    r = dispatch(replace(hero("1 immediate action"), in_combat=False), "cast_spell", spid="s")
    return r.state.actions_current, r.state.reactions_current, tuple(r.info.get("warnings", ()))


@S.case("russian", "the words the program shows are read like the original ones", ["one_round", "immediate", "swift", "long", "standard"])
def _():
    with open(os.path.join(ROOT, "wp", "i18n", "ru.json"), encoding="utf-8") as f:
        ru = json.load(f)
    return [ct.of(ru["cast_time." + k]).kind for k in ("1_round", "1_immediate_action", "1_swift_action", "8_hours", "1_standard_action")]


@S.case("catalog", "every casting time of the shipped spells is read by its first known word: how many are swift / immediate", (60, 67))
def _():
    n = {"swift": 0, "immediate": 0}
    for name in ("classic", "psionic"):
        with open(os.path.join(ROOT, "wp", "catalog", "data", "spells", name + ".json"), encoding="utf-8") as f:
            for e in json.load(f)["entries"]:
                kind = ct.of(e.get("casting_time")).kind
                if kind in n:
                    n[kind] += 1
    return n["swift"], n["immediate"]      # by hand from the lists of the data: 52 + 8, 54 + 12 + 1


if __name__ == "__main__":
    sys.exit(S.run())
