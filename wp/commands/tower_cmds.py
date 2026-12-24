"""The commands of the wizard's tower (package 86 W; wp/model/tower.py): put a bonus into the tower slots, pour mana
into it (by portions) or set the number by hand, take it away (free), the switch "I am in the tower" (a status), the
four knowledge skills of the library."""
from dataclasses import replace

from wp.commands import combat_cmds
from wp.commands.base import CommandError, command, commit
from wp.core import effects as ef
from wp.model import derived_view as dv
from wp.model import gear_view as gv
from wp.model import tower as tw
from wp.rules_data import rules as rd

BONUS_MANA = rd.ref("tower.bonus_mana")
KNOWLEDGE = rd.ref("tower.library_skills")


def _bonus(ch, iid):
    it = next((x for x in ch.items if x.iid == iid and tw.is_bonus(x)), None)
    if it is None:
        raise CommandError("no tower bonus %r" % (iid,), "not_found", values=("items", iid))
    return it


def _put(ch, it):
    return replace(ch, items=tuple(it if x.iid == it.iid else x for x in ch.items))


@command
def tower_add(ch, record=None, force=False):
    """A new bonus (the mana still to be put in). Only into the free slots of the tower (force: the editor mode)."""
    if record is None:
        raise CommandError("no record given", "no_record")
    used, most = gv.tower_used(ch), gv.tower_max(ch)
    cost = max(0, int(record.base_slot_cost))
    if not force and used + cost > most:
        raise CommandError("tower slots: %d used of %d, the bonus needs %d" % (used, most, cost), "tower_no_slots",
                           values=(used, most, cost))
    taken = {x.iid for x in ch.items}
    base = record.iid or "tower_bonus"
    iid, n = base, 1
    while iid in taken:
        n += 1
        iid = "%s_%d" % (base, n)
    it = replace(record, iid=iid, base_buff=True, mana_missing=int(rd.const("tower.bonus_mana", ch)),
                 tags=tuple(record.tags) if gv.TOWER_TAG in record.tags else tuple(record.tags) + (gv.TOWER_TAG,))
    return commit(replace(ch, items=ch.items + (it,)), "tower_add", "tower bonus %s" % it.name)


@command
def tower_pour(ch, iid="", mana=0):
    """Mana from the pool into the bonus: never more than is missing or than he has."""
    it = _bonus(ch, iid)
    have = max(0, dv.mana_pool(ch).current)
    n = min(int(mana), it.mana_missing, have)
    if n <= 0:
        raise CommandError("no mana to pour", "no_mana_pour")
    new = _put(ch, replace(it, mana_missing=it.mana_missing - n))
    new = replace(new, mana=replace(new.mana, current=new.mana.current - n))
    return commit(new, "tower_pour", "mana -%d into %s" % (n, it.name), {"mana": n})


@command
def tower_set(ch, iid="", missing=0):
    """The number by hand."""
    it = _bonus(ch, iid)
    most = int(rd.const("tower.bonus_mana", ch))
    missing = max(0, min(most, int(missing)))
    return commit(_put(ch, replace(it, mana_missing=missing)), "tower_set", "%s: mana missing %d" % (it.name, missing))


@command
def tower_remove(ch, iid=""):
    it = _bonus(ch, iid)
    return commit(replace(ch, items=tuple(x for x in ch.items if x.iid != it.iid)), "tower_remove",
                  "tower bonus %s taken away" % it.name)


@command
def tower_switch(ch, on=True, name="tower"):
    """"I am in the tower": the status of the switch, made at its first use."""
    st = tw.status(ch)
    if st is None:
        r = combat_cmds.add_status(ch, status=ef.Status(name=name, source_ref=tw.SOURCE), active=bool(on))
        return commit(r.state, "tower_switch", "tower: %s" % ("in" if on else "out"))
    new = replace(ch, statuses=tuple(
        (replace(s, active=True) if on else ef.deactivate(s)) if s.sid == st.sid else s for s in ch.statuses))
    return commit(new, "tower_switch", "tower: %s" % ("in" if on else "out"))


@command
def tower_knowledge(ch, iid="", skills=()):
    """The library: +1 to the chosen knowledge skills (four of them)."""
    it = _bonus(ch, iid)
    most = int(rd.const("tower.library_skills", ch))
    skills = tuple(skills)
    if len(skills) != most or len(set(skills)) != most:
        raise CommandError("choose %d knowledge skills" % most, "tower_knowledge_count", values=(most,))
    effects = tuple(ef.Effect(target="skill:" + s, value=1) for s in skills)
    return commit(_put(ch, replace(it, effects_off=effects)), "tower_knowledge", "%s: %s" % (it.name, ", ".join(skills)))
