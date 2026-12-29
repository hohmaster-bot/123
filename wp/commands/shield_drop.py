"""An attack made with a shield takes its bonus away until the next round (RULES/gear.md "Shields"; package 87C W4: it was only a
mark of the attack, now it is a status that comes and goes by itself)."""
from dataclasses import replace

from wp.catalog.feats_catalog import has_flag
from wp.core import effects as ef
from wp.model import feat_marks as fm
from wp.model import records as rec

SOURCE = "shield_bash"
TARGET = "shield_off"


def after(ch, record):
    """The character after an attack with this record; outside of a combat there are no rounds and nothing changes."""
    item = next((x for x in ch.items if record is not None and x.iid == record.item), None)
    if not ch.in_combat or item is None or not rec.is_shield(item) or has_flag(ch, fm.BASH):      # queue task 65: the feat keeps it
        return ch
    have = next((s for s in ch.statuses if s.source == SOURCE), None)
    if have is not None:
        return replace(ch, statuses=tuple(replace(s, active=True, name=item.name) if s.sid == have.sid else s for s in ch.statuses))
    from wp.commands import status_cmds
    st = ef.Status(item.name, source=SOURCE, effects=(ef.Effect(TARGET, 1),), kind=ef.DEBUFF, this_round=True, active=True)
    return status_cmds._put_on(ch, st, None)[0]
