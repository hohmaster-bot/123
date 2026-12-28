"""Status container view (RULES/buffs.md "Status container", package 11 A). Computed on read (D6).

One list of every status-like entry of the character, ready for the UI:
  - kind "status": entries of Character.statuses (managed by activate_status / remove_status /
    delete_status / set_status_hidden / set_status_favorite / add_status);
  - kind "injury": injuries (read only here: they work as injuries.md says, Q1);
  - kind "item": effects of a worn / held item's acting tab (read only: tied to item activation, Q2).
favorites = ids of status entries marked favorite. "hidden" is display only.
"""
from dataclasses import dataclass
from typing import Optional, Tuple

from wp.core import effects as ef
from wp.core.effects import Effect
from wp.model import derived_view as dv
from wp.model import items as itm
from wp.model import ids
from wp.model import status_kinds as sk

STATUS = "status"
INJURY = "injury"
ITEM = "item"


@dataclass(frozen=True)
class Entry:
    kind: str
    eid: str                           # status sid / "injury:<n>" / item iid
    name: str
    source: str
    active: bool
    duration: str = ""
    remaining: int = 0
    full_ticks: int = 0
    charges: Optional[Tuple[int, int]] = None    # (current, max)
    hidden: bool = False
    favorite: bool = False
    note: str = ""                     # the status note (package 30)
    condition_tag: str = "none"
    manageable: bool = False           # True only for kind "status" (the status commands act on it)
    effects: Tuple[Effect, ...] = ()   # the entry's effects (statuses, injuries: package 14 D)
    per_tick_dice: str = ""            # damage dice rolled at every tick (package 44 P3), shown on the status hover
    status_kind: str = ""              # package 56: buff / debuff / timer
    escape_dc: str = ""                # package 56: the escape DC text
    aftermath: str = ""                # package 56: the status applied after the end ("" = none)
    aftermath_ask: bool = False
    own_source: str = ""               # package 56: the player's own source of the status window
    aftermath_rule: str = ""           # package 57: the aftermath duration rule, its number, the rounds this one ran
    aftermath_n: int = 0
    rounds_lasted: int = 0
    duration_text: str = ""            # package 58: the original duration text of a spell status
    this_round: bool = False           # package 88: it goes at the next round
    nominal_rounds: int = 0            # package 58: >0 = until ended by the owner rule (the rounds it would have had)
    source_kind: str = ""              # package 72: class / race / item / spells / own / basic ... (status_kinds.py)
    stacks: int = 0                    # package 81: how many times it hangs (0 = 1)
    attacks: int = 0                   # package 83 D5: a status for N attacks, and the attacks counted
    attacks_used: int = 0
    one_roll: bool = False             # package 95R


@dataclass(frozen=True)
class ContainerView:
    entries: Tuple[Entry, ...]
    favorites: Tuple[str, ...]


def _status_entry(ch, s):
    return Entry(kind=STATUS, eid=s.sid, name=s.name, source=s.source, active=s.active, duration=s.duration,
                 remaining=s.remaining, full_ticks=s.full_ticks,
                 charges=(s.charges.current, s.charges.max) if s.charges is not None else None,
                 hidden=s.hidden, favorite=s.favorite, condition_tag=s.condition_tag, manageable=True,
                 effects=ef.effects_of(s), note=s.note, per_tick_dice=ef.tick_dice(s), stacks=s.stacks, attacks=s.attacks, attacks_used=s.attacks_used, one_roll=s.one_roll, status_kind=s.kind, escape_dc=s.escape_dc,
                 aftermath=s.aftermath, aftermath_ask=s.aftermath_ask, own_source=s.own_source,
                 aftermath_rule=s.aftermath_rule, aftermath_n=s.aftermath_n, rounds_lasted=s.rounds_lasted,
                 duration_text=s.duration_text, nominal_rounds=s.nominal_rounds, this_round=s.this_round, source_kind=sk.kind_of(ch, s))


def _injury_entries(ch):
    # stable injury ids (package 12, Q70); an injury built by hand without an id gets one here for the view
    return tuple(Entry(kind=INJURY, eid=j.jid, name=j.name or j.severity, source="injury",
                       active=True, charges=(j.charges.current, j.charges.max) if j.charges.max else None,
                       effects=j.effects, source_kind=sk.INJURY)
                 for j in ids.with_injury_ids(ch.injuries, ch.injury_counter)[0])


def _item_entries(ch):
    out = []
    for it in ch.items:
        if not itm.worn(it):
            continue
        tab = dv.item_tab(it, dv.picks(ch, it))
        if tab:
            out.append(Entry(kind=ITEM, eid=it.iid, name=it.name, source="item", active=True,
                             condition_tag=it.condition_tag, source_kind=sk.ITEM))
    return tuple(out)


def container_view(ch):
    statuses = tuple(_status_entry(ch, s) for s in ch.statuses)
    return ContainerView(entries=statuses + _injury_entries(ch) + _item_entries(ch),
                         favorites=tuple(e.eid for e in statuses if e.favorite))
