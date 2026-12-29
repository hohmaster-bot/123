"""The price of a cast in a fight = its casting time (queue task 40, point 1; RULES/combat.md "The price of a cast").

of(text) -> Price(kind, actions, reactions, long, rounds) of a casting time as it stands on the card of a spell; an unknown or
empty text = the usual standard action. The words are data: wp/rules_data/cast_times.json.
spell(sp) -> the same for a spell: its own number of actions (press.py) wins over its casting time and asks for no reaction."""
import functools
import io
import json
import os
import re
from dataclasses import dataclass, replace

from wp.model import press
from wp.rules_data import rules as rd

PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "rules_data", "cast_times.json")
WORD = re.compile(r"\d+|[^\W\d_]+")
OWN, USUAL = "own", "standard"
FULL, HIGHEST = "full_round", "complete_round"         # presets of actions.cost_presets
LONG = "cast_long"                     # the warnings of a cast in a fight
ROUNDS = "cast_rounds"


@dataclass(frozen=True)
class Price:
    kind: str
    actions: int = 0
    reactions: int = 0
    long: bool = False                 # minutes and hours: nothing is spent, it is only said
    rounds: int = 1                    # "3 rounds": the price of this round is paid, the rest is said
    now: int = 0                       # "1 round" (4 actions): at most so many in this round, the rest at the start of the next; 0 = all at once


@functools.lru_cache(maxsize=1)
def kinds():
    with io.open(PATH, encoding="utf-8") as f:
        return tuple(json.load(f)["kinds"])


@functools.lru_cache(maxsize=None)
def read(text):
    """(the kind, the number before its word) of a casting time: the first word that is known."""
    before = 1
    for word in WORD.findall(str(text or "").lower()):
        if word.isdigit():
            before = int(word)
            continue
        found = next((k for k in kinds() if word.startswith(tuple(k["words"]))), None)
        if found is not None:
            return found, before
    return next(k for k in kinds() if k["id"] == USUAL), 1


def of(text):
    kind, n = read(text)
    if kind.get("long"):
        return Price(kind["id"], long=True)
    if kind.get("free") or kind.get("reactions"):
        return Price(kind["id"], reactions=int(kind.get("reactions", 0)))
    presets = rd.const("actions.cost_presets")
    if n > 1 and kind["preset"] in (FULL, HIGHEST):
        return Price(kind["id"], int(presets[FULL]), rounds=n)
    return Price(kind["id"], int(presets[kind["preset"]]), now=int(presets[kind["split"]]) if "split" in kind else 0)


def spell(sp):
    price = of(getattr(sp, "casting_time", ""))
    own = press.of(sp, -1)
    return price if own < 0 else replace(price, kind=OWN, actions=own, reactions=0, long=False, rounds=1, now=0)


def overload_actions(sp):
    """X of the overload (RULES/classes_magic.md) = the actions of the cast, 0 = 0 (free, immediate); several rounds, minutes and
    hours = the highest price (owner 29 Dec 2026)."""
    price = spell(sp)
    return int(rd.const("actions.cost_presets")[HIGHEST]) if price.long or price.rounds > 1 else price.actions


def said(price):
    """The warnings of a cast in a fight with this price."""
    return (LONG,) if price.long else ((ROUNDS, price.rounds),) if price.rounds > 1 else ()
