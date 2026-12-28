"""Commands of the new main screen (package 94), without a new rule of the game.

- change_state(resource, delta): the arrows beside the pain and the trauma: one step up or down (never below 0), by the same way as
  every one-time change (commands/changes.py).
- switch_one(off, fid, aid, choice, label): one of several (B.7: the enemy, the terrain, the task): the statuses `off` go, then the
  button of the ability is pressed (use_active); without fid only `off` go. One command = one undo.
- hide_technique(oid, iid, on): what the player does not need is put away: at the thing it belongs to (iid: it stays while the thing
  is taken off and goes with it), without a thing at the hero. oid: a maneuver id, "way:aimed", "std:trip", "active:<ability>:<button>",
  "attack" (the attack of the thing itself) ... Only the look: a hidden thing works from every other place."""
from dataclasses import replace

from wp.commands import changes
from wp.commands.base import REGISTRY, CommandError, command, commit
from wp.core import effects as ef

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
def switch_one(ch, off=(), fid="", aid="", choice="", label=""):
    gone = tuple(s for s in ch.statuses if s.sid in tuple(off) and s.active)
    if not gone and not fid:
        raise CommandError("nothing is on", "status_not_active", values=("",))
    new = replace(ch, statuses=tuple(ef.deactivate(s) if s in gone else s for s in ch.statuses)) if gone else ch
    info = {"off": ", ".join(s.name for s in gone)}
    if fid:
        r = REGISTRY["use_active"](new, fid=fid, aid=aid, **dict({"choice": choice, "label": label} if choice else {}))
        new = r.state
        info = dict(r.info, on=1, **info)
    return commit(new, "switch_one", "%s off, %s %s on" % (info["off"], fid, aid), info)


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
