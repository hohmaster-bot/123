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
ROUND, OWN, USUAL = "round", "own", "standard"
LONG = "cast_long"                     # the warnings of a cast in a fight
ROUNDS = "cast_rounds"


@dataclass(frozen=True)
class Price:
    kind: str
    actions: int = 0
    reactions: int = 0
    long: bool = False                 # minutes and hours: nothing is spent, it is only said
    rounds: int = 1                    # "3 rounds": the price of this round is paid, the rest is said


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
    return Price(kind["id"], int(rd.const("actions.cost_presets")[kind["preset"]]), rounds=n if kind["id"] == ROUND else 1)


def spell(sp):
    price = of(getattr(sp, "casting_time", ""))
    own = press.of(sp, -1)
    return price if own < 0 else replace(price, kind=OWN, actions=own, reactions=0, long=False, rounds=1)


def overload_actions(sp):
    """X of the overload (RULES/classes_magic.md: the casting time in actions). An immediate spell has its own number in
    the data (1), minutes and hours count as a standard action (Q705)."""
    text = getattr(sp, "casting_time", "")
    price, own = of(text), read(text)[0].get("overload")
    if own is not None:
        return int(own)
    return int(rd.const("actions.standard")) if price.long else price.actions


def said(price):
    """The warnings of a cast in a fight with this price."""
    return (LONG,) if price.long else ((ROUNDS, price.rounds),) if price.rounds > 1 else ()
