"""Templates as an ability source (package 16 G6; package 87C S: a family and an order of the module Godbound).

A template (race, class-like package, monster template...) can carry effects, hit dice, feats, resource pools and
statuses. add_template copies its feats / pools / statuses into the sheet marked with source "template:<tid>"; its
effects and hit dice are read from the stored template. remove_template removes the template and EVERY contribution
marked with its source.

A template taken from the catalog (kind templates, wp/model/template_build.py) also has its tier, its group ("one family and
one order"), the scores it made (scores: (stat, before, after)) and its free choices (asks): a weapon group, a skill it makes
advanced or specialised, a feat. Nothing of the choices is written into the skills or the groups: they are read from here.
"""
from dataclasses import dataclass
from typing import Tuple

from wp.core.effects import Effect

PREFIX = "template:"
GROUP, SKILL, FIXED, FEAT = "weapon_group", "skill", "fixed", "feat"      # kinds of an ask; fixed = a skill nobody chooses
GRADE, LISTED, POINTS = "grade", "listed_skill", "points"      # package 88: one step of armor or shields; a skill of the list `families`
                                       # made advanced, or the points the player writes in by hand
SLEEP = "sleep:"                       # effect target "sleep:<ability id>": that ability does not work


@dataclass(frozen=True)
class TemplateAsk:
    """One thing the template gives by a choice (or a named skill, kind "fixed")."""
    key: str
    kind: str = GROUP
    name: str = ""
    value: str = ""                    # the group id / the skill id / the feat id; "" = not chosen yet
    label: str = ""                    # the words of a value that has none of its own (a feat the player wrote)
    tier: str = ""                     # a skill: the tier it counts as
    families: Tuple[str, ...] = ()     # a skill the player names: the catalog skills it may be of
    at: int = 0                        # a group: the level it is given at (0 = the usual one)
    raised: int = 0                    # a group: the higher tier raises it to this level
    was: int = 0                       # a group: its level when it was chosen
    finesse: bool = False              # a group: one with a finesse weapon in it
    ability: str = ""                  # the ability it belongs to (it sleeps with it)
    upto: int = 0                      # package 88, a group: the gift does not lift it above this level
    hard: int = 0                      # a group: the most difficult one that may be chosen; 0 = any
    step: int = 0                      # a group: just so many steps, the same group may be named by several
    points: int = 0                    # LISTED: the skill points instead of the skill


@dataclass(frozen=True)
class Template:
    tid: str
    name: str
    effects: Tuple[Effect, ...] = ()
    hit_dice: Tuple[int, ...] = ()     # HP of each extra hit die (max(1, die + Con mod) each, like every die)
    feats: Tuple = ()                  # Feat records (copied into Character.feats on add)
    pools: Tuple = ()                  # ResourcePool records (copied into Character.pools)
    statuses: Tuple = ()               # Status records (copied into Character.statuses)
    text: str = ""
    tier: str = ""                     # package 87C: the id of the tier taken
    tier_name: str = ""
    group: str = ""                    # package 87C: "family" / "order": one of each
    scores: Tuple[Tuple[str, int, int], ...] = ()    # (stat, the base before, the base it made)
    asks: Tuple[TemplateAsk, ...] = ()


def source_of(tid):
    return PREFIX + tid


def asleep(ch):
    """The ids of the abilities a status puts to sleep ("Thirst"); empty almost always."""
    return frozenset(e.target[len(SLEEP):] for s in ch.statuses if s.active for e in s.effects if e.target.startswith(SLEEP))


def asks(ch, kind, value=None):
    """The choices of every template that count now (kind GROUP: with this group)."""
    if not ch.templates:
        return ()
    off = asleep(ch)
    return tuple(a for t in ch.templates for a in t.asks
                 if a.kind == kind and a.value and (value is None or a.value == value) and a.ability not in off)


def skill_tiers(ch):
    """((skill id, tier), ...) of the skills the templates make advanced or specialised."""
    return tuple((a.value, a.tier) for kind in (FIXED, SKILL, LISTED) for a in asks(ch, kind)
                 if a.tier and a.value != POINTS)


def group_steps(ch, gid):
    from wp.model import group_gift as gg
    return sum(a.step or gg.steps(a.was, a.at, a.upto, a.raised) for a in asks(ch, GROUP, gid))


def grade_steps(ch, what):
    """(the steps of armor / shields the choices give, the name of what gives them)."""
    off = asleep(ch) if ch.templates else ()
    got = [t.name for t in ch.templates for a in t.asks if a.kind == GRADE and a.value == what and a.ability not in off]
    return len(got), got[-1] if got else ""


def missing(ch):
    """((template, ask), ...): the choices that are still open."""
    return tuple((t, a) for t in ch.templates for a in t.asks if not a.value)
