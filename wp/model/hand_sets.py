"""Package 87B B-1.12: a remembered set of the hands ("sword and shield", "bow"): the things by their ids with their sides."""
from dataclasses import dataclass
from typing import Tuple


@dataclass(frozen=True)
class HandSet:
    hid: str
    name: str = ""
    items: Tuple[Tuple[str, str], ...] = ()      # (item id, "left" | "right" | "both" | "")


def find(ch, hid):
    return next((x for x in ch.hand_sets if x.hid == hid), None)


def missing(ch, one):
    """The ids of the set that the character has no more."""
    have = {it.iid for it in ch.items}
    return tuple(iid for iid, _side in one.items if iid not in have)
