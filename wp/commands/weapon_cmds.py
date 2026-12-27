"""Loading a crossbow, and the buttons after an attack (package 87D N5, N9; RULES/combat.md "Loading", "After an attack")."""
from dataclasses import replace

from wp.commands import morale_cmds, status_cmds
from wp.commands.action_cmds import actions_current, actions_max, pay_press
from wp.commands.base import REGISTRY, CommandError, command, commit
from wp.core import effects as ef
from wp.model import derived_view as dv
from wp.model import items as itm
from wp.model import weapon_props as wpr

SOURCE = "after:"
FEAT = "feat:"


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
    from wp.model import stance_view as stv
    out += [(FEAT + f.fid, a) for f in ch.feats for a in f.after if stv.reached(ch, f) and not stv.sleeps(ch, f)
            and (not a.pays or any(p.pid == a.pays.partition(":")[0] for p in ch.pools))]     # package 88
    return tuple(out)


def _find(ch, where, aid):
    if where.startswith(FEAT):
        return next((a for f in ch.feats if FEAT + f.fid == where for a in f.after if a.aid == aid), None)
    for m in ch.maneuvers:
        if m.mid == where and m.special is not None:
            return next((a for a in m.special.after if a.aid == aid), None)
    return next((a for e in ch.weapons for line in e.lines if "%s.%s" % (e.gid, line.lid) == where
                 for a in line.after if a.aid == aid), None)


def _aimed(status, iid):
    """The entry of the status; the weapon "@weapon" of an effect = the weapon of the attack (package 93)."""
    out = dict(status)
    if out.get("effects"):
        out["effects"] = [dict(e, weapon=iid) if e.get("weapon") == "@weapon" else dict(e) for e in out["effects"]]
    return out


def _worn(ch, iid, n):
    """The weapon n HP poorer; None = at 0 HP."""
    it = next((x for x in ch.items if x.iid == iid), None)
    if it is None or it.destroyed or not itm.tracked(it):
        return ch
    p = dv.picks(ch, it)
    new = itm.with_hp(it, 0) if n is None else itm.damaged(it, n, p)
    return replace(ch, items=tuple(new if x.iid == iid else x for x in ch.items))


@command
def after_attack(ch, where="", aid="", lid=0, iid=""):
    """What happened by the last attack, said by the player: gives what the button says. lid = the line of the combat log of
    that attack (one press of a button an attack); iid = the weapon of that attack (package 93: what it loses)."""
    a = _find(ch, where, aid)
    if a is None:
        raise CommandError("no button %r" % (aid,), "not_found", values=("after", aid))
    info, new = {}, ch
    if a.pays:
        pid, _sep, n = a.pays.partition(":")
        new = REGISTRY["spend_pool"](ch, pid=pid, n=int(n or 1)).state
        info["pool"], info["gained"] = next(p.name for p in new.pools if p.pid == pid), -int(n or 1)
    back = min(a.action_back, actions_max(ch) - actions_current(ch)) if ch.in_combat else 0
    if back > 0:
        have = actions_current(ch) + back
        new = replace(new, actions_current=None if have >= actions_max(ch) else have)
        info["action_back"] = back
    if a.morale and ch.in_combat:
        new = morale_cmds.set_morale(new, delta=a.morale).state
        info["morale"] = a.morale
    pid, _sep, amount = a.pool.partition(":")
    if pid and any(p.pid == pid for p in new.pools):
        r = REGISTRY["gain_pool"](new, pid=pid, amount=amount or "1")
        new = r.state
        info["pool"], info["gained"] = next(p.name for p in new.pools if p.pid == pid), r.info["gained"]
    entry, stack = _aimed(a.status, iid), False
    if entry.get("name"):
        stack = entry.pop("add_stack", False)                  # package 93: pressed again = one stack more, like a technique
        st = status_cmds._built(entry, None, False, status_cmds.CATALOG + entry["id"] if entry.get("id") else SOURCE + where + "." + aid)
        have = status_cmds._same(new, st)
        ticks = st.full_ticks if st.duration == ef.TICKS else None
        info["gave_status"] = st.name
        if have is None or not have.active:
            new = status_cmds._put_on(new, st, ticks)[0]
        else:
            again = replace(st, sid=have.sid, active=True, remaining=ticks or 0, temp_hp_left=have.temp_hp_left,
                            stacks=max(1, have.stacks) + 1 if stack else have.stacks)
            new = replace(new, statuses=tuple(again if s.sid == have.sid else s for s in new.statuses))
        if a.breaks_at and next(max(1, s.stacks) for s in new.statuses if s.name == st.name and s.active) >= a.breaks_at:
            new, info["broke"] = _worn(new, iid, None), True
    if a.wear:
        new, info["wear"] = _worn(new, iid, a.wear), a.wear
    return commit(new, "after_attack", "after the attack: %s" % a.name, dict(info, name=a.name))
