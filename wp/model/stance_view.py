"""Stances (RULES/combat.md "Stances", package 12, Q74). Computed on read (D6).

A stance is a FEAT with is_stance = True. The character has one active stance (Character.active_stance:
a feat id or None). A stance feat's effects apply ONLY while it is the active stance; ordinary feats
always apply (derived_view.feat_bonuses). No lock and no combat rule: the player switches it with
set_active_stance; end_combat does not change it. Stances are NOT statuses in the container.
"""
from dataclasses import dataclass
from typing import Optional, Tuple

from wp.model import template


@dataclass(frozen=True)
class StanceEntry:
    fid: str
    title: str
    active: bool
    need: object = ""                  # package 87D: why it cannot be taken now: "weapon" / the level; "" = it can


@dataclass(frozen=True)
class StanceView:
    stances: Tuple[StanceEntry, ...]
    active: Optional[str]


OWN_SOURCE = "own"                     # an ability the player wrote


def sleeps(ch, feat):
    """Package 87C: a status puts an ability of a template to sleep ("Thirst": the fencing of the Alazar)."""
    return feat.source.startswith(template.PREFIX) and feat.fid in template.asleep(ch)


def of_group(ch, feat):
    """(entry, GroupStance) of a stance a weapon group / style brings, or None."""
    return next(((e, s) for e in ch.weapons for s in e.stances if feat.fid == "%s.%s" % (e.gid, s.fid)), None) if feat.is_stance else None


def stance_need(ch, feat):
    """Package 87D N7: "" = this stance of a group works now, "weapon", else the level it needs (a number)."""
    got = of_group(ch, feat)
    if got is None or not (got[1].level or got[1].kinds):
        return ""
    from wp.model import mastery as mst
    from wp.model import style_lines as sln
    e, s = got
    if mst.level_in_use(ch, e.gid, s.kinds) < s.level:
        return s.level
    return "" if not s.kinds or sln.in_use(ch, e, s.kinds) else "weapon"


def sleeper(ch, feat):
    """The name of the status an ability sleeps by."""
    return next((s.name for s in ch.statuses if s.active and any(e.target == template.SLEEP + feat.fid for e in s.effects)), "")


def reached(ch, feat):
    """Package 83 A8: an own class ability of a higher level is kept on the sheet and does not count yet."""
    return (feat.source != OWN_SOURCE or feat.class_level <= ch.level) and not sleeps(ch, feat)


def feat_applies(ch, feat):
    """Ordinary feat: always. Stance feat: only while it is the active stance. An own ability: from its level."""
    return reached(ch, feat) and (not feat.is_stance or ch.active_stance == feat.fid and stance_need(ch, feat) == "")


def stance_view(ch):
    active = ch.active_stance if any(f.fid == ch.active_stance and f.is_stance for f in ch.feats) else None
    return StanceView(stances=tuple(StanceEntry(f.fid, f.title or f.fid, f.fid == active, stance_need(ch, f))
                                    for f in ch.feats if f.is_stance),
                      active=active)
