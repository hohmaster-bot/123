"""Damage to the character (package 73, L1: UI/DESIGN_SYSTEM.md 10.3, RULES/resources.md "A hit from parts").

hit(ch, command, rows, skip, given): the one path of every hit: the rows are reduced (model/hit_parts.py), the stat rows
change their stats, the HP rows go through temporary HP and its analogs, then ONE balance loss = HP part + 2 x stat
damage + 3 x drain, one overflow into OT, one pain. take_hit(rows) = the damage window; take_damage = the one-row case
(and its older list of typed parts).
"""
from dataclasses import replace

from wp.commands import edit_cmds
from wp.commands.base import CommandError, command, commit
from wp.commands.combat_cmds import _negative_hp
from wp.core import damage as dm
from wp.model import bridge
from wp.model import hit_parts as hp
from wp.rules_data import rules as rd


def _stats(ch, results, note=""):
    """The stat rows: damage and "other" raise the damage of the stat, drain raises its drain (with its entry, whose
    text is `note`: what did it)."""
    results = [r for r in results if r.row.stat and r.after]
    if not results:
        return ch
    abilities = dict(ch.abilities)
    for r in results:
        old = abilities[r.row.stat]
        if r.row.kind == hp.DRAIN:
            ab = replace(old, permanent=old.permanent + r.after)
            ab = replace(ab, drain_notes=edit_cmds.drain_notes(old, ab, note))
        else:
            ab = replace(old, damage=old.damage + r.after)
        abilities[r.row.stat] = ab
    return replace(ch, abilities=abilities)


HALF = rd.ref("effect.half_divisor")


def halved(rows):
    """Package 87C: a hit the sheet lets the character take by half (effect target "half_damage"): every number, rounded down."""
    return tuple((max(1, int(r[0]) // HALF),) + tuple(r[1:]) if int(r[0]) > 1 else tuple(r) for r in rows)


def concentration(ch, lost):
    """((name, DC), ...) of the statuses that need concentration now that HP were lost (package 87C)."""
    return tuple((s.name, s.concentration + lost) for s in ch.statuses if s.active and s.concentration > 0) if lost > 0 else ()


def hit(ch, name, rows, skip=(), given=None, note="", half=False):
    rows = halved(rows) if half else rows
    try:
        parsed = hp.parse(rows)
    except hp.HitError as e:
        raise CommandError(str(e), e.reason, values=e.values)
    results = hp.reduced(ch, parsed, tuple(skip), given)
    new = _stats(ch, results, note)
    body = [[r.row.types, r.after] for r in results if not r.row.stat]
    v, rep = dm.land(bridge.to_vitals(new), body, hp.balance_extra(ch, results))
    new = bridge.from_vitals(new, v, pain_source=bridge.OVERFLOW if rep.hp_loss else edit_cmds.ABILITY_PAIN_SOURCE)
    if ch.in_combat and rep.hp_loss > 0:
        # owner homerule: a hit that reached HP/balance lowers the balance cap by 1 this combat (stat damage does not, Q450)
        new = replace(new, balance_cap_hits=new.balance_cap_hits + 1)
    new = _negative_hp(ch, new)
    hard = concentration(new, rep.hp_loss)
    return commit(new, name, "hit %d -> hp -%d, balance -%d, OT +%d, pain +%d" % (
        rep.after_reduction, rep.hp_loss, rep.balance_loss, rep.overflow, rep.pain_added), dict(
        {"report": rep}, **({"concentration": hard} if hard else {})))


@command
def take_hit(ch, rows=(), skip=(), note="", half=False):
    """One hit from parts: rows = ((number, tag, ...), ...) (model/hit_parts.py); skip = the reductions the player
    switched off for this hit ("dr", "resist:fire", "percent:cold"); note = what did it (kept with a drain); half (package
    87C) = the tick "half of this damage" of an ability."""
    return hit(ch, "take_hit", rows, skip, note=note, half=half)


@command
def take_damage(ch, amount=0, dtype=dm.PHYSICAL, parts=None, reductions=None, skip=()):
    """One hit: amount of dtype, or several typed parts [(amount, dtype), ...]. The sheet's DR and resistances
    (effects "dr", "resist:<type>", package 16 D) apply per part; skip = the reductions the player switched off
    for this hit; `reductions` = extra values typed by the caller (the larger one counts)."""
    rows = [(amount, dtype)] if parts is None else [(int(a), t) for a, t in parts]
    return hit(ch, "take_damage", rows, skip, reductions)
