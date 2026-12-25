"""The throw of a damage (package 87A M6a): one command, one undo, one line of the combat log. It pays the common price of
the switches in it and gives what they give; the text is written by the window (app/strike.py) from the attack it is of."""
from dataclasses import replace

from wp.commands import morale_cmds, press_cmds, status_cmds
from wp.commands.action_cmds import actions_current, actions_max
from wp.commands.base import CommandError, command, commit
from wp.core import effects as ef
from wp.model import actives
from wp.model import movement
from wp.model import restores as rst
from wp.model import special as spc
from wp.model import strike as stk

DAMAGE = "#damage"                     # its counter among the presses of the round: a plain throw is a line too
SOURCE = "strike:"


def _pay(ch, chosen, info):
    for s in chosen:
        if s.charges is not None and s.charges.current < 1:
            raise CommandError("no charges left: %s" % s.name, "no_charges_left", values=(s.name,))
    for p in stk.prices(ch, chosen):
        if p.have < p.need:
            args = (p.name, p.need, p.have) if p.kind == "pool" else (p.need, p.have)
            raise CommandError("not enough %s: need %d, have %d" % (p.name or p.kind, p.need, p.have),
                               spc.SHORT + p.kind, values=args)
        info["paid_" + p.kind] = p.need
        if p.name:
            info["paid_name"] = p.name
        ch = rst.put(ch, rst.POOL + p.ref if p.kind == "pool" else p.kind, p.have - p.need)
    return ch


def _after(ch, chosen):
    """The uses are counted; a switch that pays goes off, a free one stays as it was."""
    sids, out = {s.sid for s in chosen}, []
    for s in ch.statuses:
        if s.sid in sids and stk.pays(s):
            if s.charges is not None:
                s = replace(s, charges=replace(s.charges, current=s.charges.current - 1))
            s = ef.deactivate(s)
        out.append(s)
    return replace(ch, statuses=tuple(out))


def _give(ch, s, info):
    back = min(stk.number(s, "action_back"), actions_max(ch) - actions_current(ch))
    if back > 0 and ch.in_combat:
        have = actions_current(ch) + back
        ch = replace(ch, actions_current=None if have >= actions_max(ch) else have)
        info["action_back"] = info.get("action_back", 0) + back
    if stk.number(s, "morale") and ch.in_combat:
        ch = morale_cmds.set_morale(ch, delta=stk.number(s, "morale")).state
    if s.strike.get("give_pool") and stk.number(s, "give_amount") > 0:
        ref = str(s.strike["give_pool"])
        p = next((x for x in ch.pools if ref in (x.pid, x.name)), None)
        key = rst.POOL + p.pid if p is not None else ref
        if p is not None or ref in rst.BASE:
            ch = rst.add(ch, key, stk.number(s, "give_amount"))
    entry = dict(s.strike.get("give_status") or {})
    if entry.get("name"):
        st = status_cmds._built(entry, None, False, SOURCE + s.sid)
        have = status_cmds._same(ch, st)
        info["gave_status"] = st.name
        if have is None or not have.active:
            return status_cmds._put_on(ch, st, st.full_ticks if st.duration == ef.TICKS else None)[0]
        again = replace(st, sid=have.sid, active=True, remaining=st.full_ticks if st.duration == ef.TICKS else 0,
                        temp_hp_left=have.temp_hp_left, stacks=have.stacks)
        ch = replace(ch, statuses=tuple(again if x.sid == have.sid else x for x in ch.statuses))
    return ch


def take(ch, sids, info):
    """The switches of a thrown damage: paid, counted, what they give; also inside the attack itself when both are thrown at
    once (package 87B)."""
    chosen = []
    for sid in sids:
        s = next((x for x in stk.switches(ch) if x.sid == sid), None)
        if s is None:
            raise CommandError("no switch of the damage %r" % (sid,), "no_status_id", values=(sid,))
        chosen.append(s)
    if chosen:
        info["with"] = ", ".join(s.name for s in chosen)
    new = _after(_pay(ch, chosen, info), chosen)
    for s in chosen:
        new = _give(new, s, info)
    return new


@command
def throw_damage(ch, name="", sids=(), ends=""):
    """name = the attack in words (the journal line); sids = the switches in this damage; ends = the status whose charge
    this damage uses up (package 87A2)."""
    info = {}
    new = take(ch, sids, info)
    if ends:
        info["ended"] = ", ".join(s.name for s in actives.running(new, ends))
        new = press_cmds.off(new, ends)
    return commit(movement.used(new, DAMAGE), "throw_damage", "damage of %s" % name, info)
