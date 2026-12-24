"""The ways of moving everybody has (package 87A2 D1; RULES/combat.md "Movement"): data (rules_data/moves.json), nothing on
the sheet. Whether a way is a movement does not depend on its price: "Charge" for two actions is one movement too."""
import io
import json
import os
from dataclasses import dataclass, field
from typing import Any, Dict

from wp.core import effects as ef

PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "rules_data", "moves.json")
PLAIN = "move"                         # the button itself
WAY, TEXT = "way", "text"
SOURCE = "move:"                       # Status.source of what a way puts on


@dataclass(frozen=True)
class Way:
    id: str
    list: str = WAY
    cost: str = ""                     # a preset of actions.cost_presets
    moves: bool = True
    status: Dict[str, Any] = field(default_factory=dict)


def _load(path=PATH):
    with io.open(path, encoding="utf-8") as f:
        return tuple(Way(**w) for w in json.load(f)["moves"])


EVERY = _load()
WAYS = tuple(w for w in EVERY if w.list == WAY)
TEXTS = tuple(w for w in EVERY if w.list == TEXT)


def way(wid):
    return next((w for w in EVERY if w.id == wid), None)


def status(w, name, note):
    """What the way puts on until the next round, or None."""
    if not w.status:
        return None
    effects = tuple(ef.Effect(t, 1) for t in w.status.get("effects", ()))
    return ef.Status(name or w.id, effects=effects, this_round=True, kind=w.status["kind"], note=note, source=SOURCE + w.id)
