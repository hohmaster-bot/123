"""The lines of a combat style / weapon group (package 83 D1, RULES/combat.md "Styles"): which of them work now. A line
works by itself from its level while a weapon of the style (or of its kinds) is in use; a line bound to a stance only in
one of the stances of the style. Its effects and triggers act as a source "style:<group id>"."""
from wp.model import items as itm
from wp.model import mastery as mst
from wp.model import records as rec
from wp.model.maneuver_records import of_rules

SOURCE = "style:"


def _held(ch):
    return [it for it in ch.items if itm.in_hand(it) and rec.attack_groups(it)]


def in_use(ch, e, kinds=()):
    """A weapon of the group (of one of the kinds) is in the hands; without one in the hands, the unarmed attack of it."""
    held = [it for it in _held(ch) if not (itm.beside(it) and e.gid not in rec.attack_groups(it, ch))]
    for it in held:
        if e.gid in rec.attack_groups(it, ch) and (not kinds or it.wkind in kinds):
            return True
    if any(itm.takes_the_fist(it) for it in ch.items if itm.in_hand(it)):
        return False
    if kinds and rec.UNARMED not in kinds:
        return False
    bare = next((r for r in ch.attacks if r.item == rec.UNARMED), None) or rec.default_unarmed()
    return bare.group == e.gid or rec.UNARMED in kinds or e.unarmed


def _qualified(ch, e, line):
    """Package 87D: a weapon of the group is held that its owner is qualified with (without the -4)."""
    held = [it for it in _held(ch) if e.gid in rec.attack_groups(it, ch) and (not line.kinds or it.wkind in line.kinds)]
    return not held or any(mst.level_with(ch, it, e.gid) >= mst.needed(ch, e.gid, it) for it in held)


def stance_ids(e):
    return tuple("%s.%s" % (e.gid, s.fid) for s in e.stances)


def needs_stance(e, line):
    return line.stance_only or e.stance_only and not line.stance_free


def why_off(ch, e, line):
    """"" while the line works, else "rules" / "level" / "weapon" / "stance"."""
    if not e.works_in(ch) or not of_rules(ch, line.module):
        return "rules"
    have = mst.level_in_use(ch, e.gid, line.kinds) if line.level or line.until_level else 0
    if line.level and have < line.level or line.until_level and have >= line.until_level:   # package 84: THE LEVEL
        return "level"
    if not in_use(ch, e, line.kinds):
        return "weapon"
    if line.qualified and not _qualified(ch, e, line):
        return "level"
    if needs_stance(e, line) and ch.active_stance not in stance_ids(e):
        return "stance"
    return ""


def working(ch):
    """((entry, line), ...) of every line that works now."""
    return tuple((e, line) for e in ch.weapons for line in e.lines if not why_off(ch, e, line))


def sources(ch):
    """(source id, effects) like quirks and templates (derived_view.other_sources)."""
    return [(SOURCE + e.gid, line.effects) for e, line in working(ch) if line.effects]


def carriers(ch):
    """(source id, triggers) of the working lines (model/trigger_view.py)."""
    return [(SOURCE + e.gid, line.triggers) for e, line in working(ch) if line.triggers]
