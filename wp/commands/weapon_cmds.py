"""Loading a crossbow, and the buttons after an attack (package 87D N5, N9; RULES/combat.md "Loading", "After an attack")."""
from dataclasses import replace

from wp.commands import morale_cmds, status_cmds
from wp.commands.action_cmds import actions_current, actions_max, pay_press
from wp.commands.base import CommandError, command, commit
from wp.core import effects as ef
from wp.model import weapon_props as wpr

SOURCE = "after:"


@command
def reload_weapon(ch, iid=""):
    """Load the weapon: in combat for its actions, outside for nothing; short of actions = the usual warning."""
    it = ch.item(iid)
    cost = wpr.reload_cost(ch, it)
    if not cost:
        raise CommandError("%s is not loaded by hand" % it.name, "no_reload", values=(it.name,))
    if not it.unloaded:
        raise CommandError("%s is loaded" % it.name, "already_loaded", values=(it.name,))
    done = {x.iid for x in wpr.loaded_with(ch, it)}
    new = replace(ch, items=tuple(replace(x, unloaded=False) if x.iid in done else x for x in ch.items))
    new, info = pay_press(new, cost, {"n": len(done)})
    return commit(new, "reload_weapon", "loaded %s" % it.name, info)


def rows(ch, kind, oid, group="", wkind=""):
    """((where, After), ...) of an attack: the ones of the technique, then the ones of the working lines of its group."""
    out = []
    if kind == "maneuver":
        m = next((x for x in ch.maneuvers if x.mid == oid), None)
        out += [(oid, a) for a in (m.special.after if m is not None and m.special is not None else ())]
    from wp.model import style_lines as sln
    for e, line in sln.working(ch):
        if e.gid == group and (not line.kinds or wkind in line.kinds):
            out += [("%s.%s" % (e.gid, line.lid), a) for a in line.after]
    return tuple(out)


def _find(ch, where, aid):
    for m in ch.maneuvers:
        if m.mid == where and m.special is not None:
            return next((a for a in m.special.after if a.aid == aid), None)
    return next((a for e in ch.weapons for line in e.lines if "%s.%s" % (e.gid, line.lid) == where
                 for a in line.after if a.aid == aid), None)


@command
def after_attack(ch, where="", aid="", lid=0):
    """What happened by the last attack, said by the player: gives what the button says. lid = the line of the combat log of
    that attack (one press of a button an attack)."""
    a = _find(ch, where, aid)
    if a is None:
        raise CommandError("no button %r" % (aid,), "not_found", values=("after", aid))
    info, new = {}, ch
    back = min(a.action_back, actions_max(ch) - actions_current(ch)) if ch.in_combat else 0
    if back > 0:
        have = actions_current(ch) + back
        new = replace(new, actions_current=None if have >= actions_max(ch) else have)
        info["action_back"] = back
    if a.morale and ch.in_combat:
        new = morale_cmds.set_morale(new, delta=a.morale).state
        info["morale"] = a.morale
    entry = dict(a.status)
    if entry.get("name"):
        st = status_cmds._built(entry, None, False, SOURCE + where + "." + aid)
        have = status_cmds._same(new, st)
        ticks = st.full_ticks if st.duration == ef.TICKS else None
        info["gave_status"] = st.name
        if have is None or not have.active:
            new = status_cmds._put_on(new, st, ticks)[0]
        else:
            again = replace(st, sid=have.sid, active=True, remaining=ticks or 0, temp_hp_left=have.temp_hp_left)
            new = replace(new, statuses=tuple(again if s.sid == have.sid else s for s in new.statuses))
    return commit(new, "after_attack", "after the attack: %s" % a.name, dict(info, name=a.name))
