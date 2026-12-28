"""Commands of the new main screen (package 94), without a new rule of the game.

- change_state(resource, delta): the arrows beside the pain and the trauma: one step up or down (never below 0), by the same way as
  every one-time change (commands/changes.py).
- switch_one(off, fid, aid, choice, label): one of several (B.7: the enemy, the terrain, the task): the statuses `off` go, then the
  button of the ability is pressed (use_active); without fid only `off` go. One command = one undo.
- step_status(aid, delta): the arrows of a status with stacks that stands in the header (package 94B: Vulnerability): one more puts it
  on, the last one off ends it; no price (the price of an action is shed_status).
- hide_technique(oid, iid, on): what the player does not need is put away: at the thing it belongs to (iid: it stays while the thing
  is taken off and goes with it), without a thing at the hero. oid: a maneuver id, "way:aimed", "std:trip", "active:<ability>:<button>",
  "attack" (the attack of the thing itself) ... Only the look: a hidden thing works from every other place."""
from dataclasses import replace

from wp.commands import changes
from wp.commands.base import REGISTRY, CommandError, command, commit
from wp.core import effects as ef
from wp.rules_data import rules as rd

STATES = ("ot", "pain")


@command
def change_state(ch, resource="", delta=0):
    if resource not in STATES:
        raise CommandError("the state is ot or pain", "not_allowed", values=(resource,), allowed=STATES)
    now = int(changes.value(ch, resource))
    delta = max(int(delta), -now)
    if not delta:
        raise CommandError("%s cannot go below 0" % resource, "out_of_range", values=(now - 1, 0, None), min=0, max=None, parameter="delta")
    new = changes.apply(ch, resource, delta, "")
    return commit(new, "change_state", "%s %+d" % (resource, delta), {"value": changes.value(new, resource)})


@command
def switch_one(ch, off=(), fid="", aid="", choice="", label="", sid=""):
    """sid (package 94B) = the status that goes on in the place of the others: a kind of an attack."""
    gone = tuple(s for s in ch.statuses if s.sid in tuple(off) and s.active)
    if not gone and not fid and not sid:
        raise CommandError("nothing is on", "status_not_active", values=("",))
    new = replace(ch, statuses=tuple(ef.deactivate(s) if s in gone else s for s in ch.statuses)) if gone else ch
    info = {"off": ", ".join(s.name for s in gone)}
    if not fid and not sid:
        info["name"] = "%s \u2014" % info["off"].partition(":")[0]             # "Enemy -": nothing is chosen
    if fid:
        r = REGISTRY["use_active"](new, fid=fid, aid=aid, **dict({"choice": choice, "label": label} if choice else {}))
        new = r.state
        before = {s.sid for s in ch.statuses if s.active}
        info = dict(r.info, on=1, **info)
        info["name"] = next((s.name for s in new.statuses if s.active and s.sid not in before), "") or info.get("name", "")      # "Enemy: Undead"
    if sid:
        new = REGISTRY["activate_status"](new, sid=sid).state
        info = dict(info, on=1, name=next(s.name for s in new.statuses if s.sid == sid))
    return commit(new, "switch_one", "%s off, %s %s on" % (info["off"], fid or sid, aid), info)


def _with(have, oid, on):
    return tuple(x for x in have if x != oid) + ((oid,) if on else ())


@command
def hide_technique(ch, oid="", iid="", on=True):
    if not oid:
        raise CommandError("what is hidden", "not_found", values=("technique", oid))
    if iid:
        if not any(i.iid == iid for i in ch.items):
            raise CommandError("no item %r" % (iid,), "not_found", values=("items", iid))
        new = replace(ch, items=tuple(replace(i, hidden_techniques=_with(i.hidden_techniques, oid, on)) if i.iid == iid else i
                                      for i in ch.items))
    else:
        new = replace(ch, hidden_techniques=_with(ch.hidden_techniques, oid, on))
    return commit(new, "hide_technique", "%s %s" % (oid, "hidden" if on else "shown"))


def hanging(ch, aid):
    """The status of the sheet with this id of the catalog that is on now, or None."""
    return next((s for s in ch.statuses if ef.is_effective(s) and (s.sid == aid or s.sid.rpartition("_")[0] == aid or s.source == "catalog:" + aid)), None)


@command
def step_status(ch, aid="", delta=0):
    have, most = hanging(ch, aid), int(rd.const("effect.status_stacks_max", ch))
    now = max(1, have.stacks) if have is not None else 0
    to = max(0, min(most, now + int(delta)))
    if to == now:
        raise CommandError("0 .. %d" % most, "out_of_range", values=(now + int(delta), 0, most), min=0, max=most, parameter="delta")
    new = ch
    if have is None:
        from wp.commands.status_cmds import _shipped
        r = REGISTRY["apply_status"](new, entry=_shipped(aid))
        new, have = r.state, hanging(r.state, aid)
    left = replace(have, stacks=to) if to else ef.deactivate(replace(have, stacks=1))
    new = replace(new, statuses=tuple(left if s.sid == have.sid else s for s in new.statuses))
    return commit(new, "step_status", "%s: %d" % (have.name, to), {"name": have.name, "value": to})
